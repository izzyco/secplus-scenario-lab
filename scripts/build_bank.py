#!/usr/bin/env python3
"""Validate cluster files, merge to data/bank.json, rebalance answer keys per set.

Usage: python3 scripts/build_bank.py
Exits non-zero with every validation error listed.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ASSIGNMENTS = json.loads((DATA / "assignments.json").read_text())
OBJECTIVES = json.loads((DATA / "objectives.json").read_text())
DOMAINS = {d["id"]: d for d in OBJECTIVES["domains"]}
OBJ_TO_DOMAIN = {
    obj: d["id"]
    for d in OBJECTIVES["domains"]
    for obj in d["objectives"]
}
REQUIRED = {
    "set", "domain", "objective", "difficulty", "stem",
    "options", "answer", "explanation", "takeaway",
}
DIFFS = {"easy", "medium", "hard"}
SEED = 801
errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'+/-]+\b", text))


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def main() -> int:
    all_questions: list[dict] = []
    seen_stems: dict[str, str] = {}
    seen_options: dict[str, str] = {}
    rng = random.Random(SEED)

    for cluster_id, spec in ASSIGNMENTS["clusters"].items():
        path = DATA / "clusters" / spec["file"]
        if not path.exists():
            fail(f"{cluster_id}: missing {path}")
            continue
        try:
            payload = json.loads(path.read_text())
        except Exception as exc:
            fail(f"{cluster_id}: invalid JSON: {exc}")
            continue
        if not isinstance(payload, dict) or payload.get("cluster") != cluster_id:
            fail(f"{cluster_id}: top-level cluster field must be {cluster_id!r}")
            continue
        qs = payload.get("questions")
        if not isinstance(qs, list):
            fail(f"{cluster_id}: questions must be a list")
            continue

        expected_sets = {s: sum(objs.values()) for s, objs in spec["sets"].items()}
        if len(qs) != sum(expected_sets.values()):
            fail(f"{cluster_id}: got {len(qs)} questions, expected {sum(expected_sets.values())}")

        actual: dict[str, Counter] = {s: Counter() for s in spec["sets"]}
        diff_counts = Counter()
        letters = Counter()

        for idx, q in enumerate(qs, 1):
            tag = f"{cluster_id} q{idx}"
            if not isinstance(q, dict):
                fail(f"{tag}: not an object")
                continue
            missing = REQUIRED - set(q)
            if missing:
                fail(f"{tag}: missing {sorted(missing)}")
                continue
            extra = set(q) - REQUIRED
            if extra:
                fail(f"{tag}: unexpected fields {sorted(extra)}")

            qset = q["set"]
            if qset not in spec["sets"]:
                fail(f"{tag}: set {qset!r} not in cluster assignment")
                continue
            actual[qset][q["objective"]] += 1

            if q["objective"] not in OBJ_TO_DOMAIN:
                fail(f"{tag}: unknown objective {q['objective']!r}")
            elif q["domain"] != OBJ_TO_DOMAIN[q["objective"]]:
                fail(f"{tag}: domain {q['domain']!r} does not match objective {q['objective']}")
            if q["difficulty"] not in DIFFS:
                fail(f"{tag}: bad difficulty {q['difficulty']!r}")

            stem = q["stem"]
            if not isinstance(stem, str) or word_count(stem) < 35 or word_count(stem) > 95:
                wc = word_count(stem) if isinstance(stem, str) else "n/a"
                fail(f"{tag}: stem word count {wc}, expected 35-95")
            if not stem.rstrip().endswith("?"):
                fail(f"{tag}: stem should end with a question mark")
            stem_key = norm(stem[:110])
            if stem_key in seen_stems:
                fail(f"{tag}: duplicate stem opening with {seen_stems[stem_key]}")
            else:
                seen_stems[stem_key] = tag

            opts = q["options"]
            if not isinstance(opts, list) or len(opts) != 4:
                fail(f"{tag}: need exactly 4 options")
                continue
            if any(not isinstance(o, str) or not o.strip() for o in opts):
                fail(f"{tag}: empty or non-string option")
                continue
            if len({norm(o) for o in opts}) != 4:
                fail(f"{tag}: duplicate options")
            if any(re.match(r"^\s*[A-D][\).:\-]\s*", o, re.I) for o in opts):
                fail(f"{tag}: option has a letter prefix")
            if any(re.search(r"\b(all|none) of the above\b", o, re.I) for o in opts):
                fail(f"{tag}: all/none of the above option")
            opt_key = norm(opts[0])
            if opt_key in seen_options:
                fail(f"{tag}: duplicate first option with {seen_options[opt_key]}")
            else:
                seen_options[opt_key] = tag

            ans = q["answer"]
            if not isinstance(ans, int) or isinstance(ans, bool) or not 0 <= ans <= 3:
                fail(f"{tag}: answer must be int 0-3")
            else:
                letters[ans] += 1

            expl = q["explanation"]
            if not isinstance(expl, str) or len(expl) < 160 or len(expl) > 1400:
                fail(f"{tag}: explanation length {len(expl) if isinstance(expl, str) else 'n/a'}, expected 160-1400 chars")
            if isinstance(expl, str) and re.search(r"\b(option|choice)\s+[A-D]\b|\([A-D]\)", expl, re.I):
                fail(f"{tag}: explanation refers to an option letter")
            if not isinstance(q["takeaway"], str) or len(q["takeaway"]) < 20:
                fail(f"{tag}: takeaway missing/too short")

            diff_counts[q["difficulty"]] += 1
            all_questions.append(q)

        for s, expected in spec["sets"].items():
            for obj, want in expected.items():
                got = actual[s][obj]
                if got != want:
                    fail(f"{cluster_id}: set {s} objective {obj} count {got}, expected {want}")
            if sum(actual[s].values()) != expected_sets[s]:
                fail(f"{cluster_id}: set {s} total {sum(actual[s].values())}, expected {expected_sets[s]}")
        if letters and max(letters.values()) - min(letters.values()) > len(qs):
            fail(f"{cluster_id}: answer key badly skewed {dict(letters)}")

    # Global checks
    if len(all_questions) != 200:
        fail(f"total questions {len(all_questions)}, expected 200")
    if errors:
        print("VALIDATION ERRORS:")
        for e in errors:
            print(" -", e)
        print(f"\n{len(errors)} error(s)")
        return 1

    # Stable content IDs before any option shuffling.
    for q in all_questions:
        q["qid"] = hashlib.sha1(q["stem"].encode("utf-8")).hexdigest()[:10]
    ids = Counter(q["qid"] for q in all_questions)
    dup_ids = [qid for qid, n in ids.items() if n > 1]
    if dup_ids:
        fail(f"qid collision: {dup_ids}")
        return 1

    # Rebalance each set to 13/13/12/12, preserving the correct option text.
    for set_name in "ABCD":
        group = [q for q in all_questions if q["set"] == set_name]
        if len(group) != 50:
            fail(f"set {set_name}: {len(group)} questions, expected 50")
            continue
        pool = [j for j in range(4) for _ in range(50 // 4)] + list(range(50 % 4))
        rng.shuffle(pool)
        for q, target in zip(group, pool):
            correct = q["options"][q["answer"]]
            others = [o for j, o in enumerate(q["options"]) if j != q["answer"]]
            rng.shuffle(others)
            q["options"] = others[:target] + [correct] + others[target:]
            q["answer"] = target
            assert q["options"][q["answer"]] == correct
        rng.shuffle(group)

    # Set order is A, B, C, D with each set shuffled for domain interleaving.
    ordered = []
    for set_name in "ABCD":
        group = [q for q in all_questions if q["set"] == set_name]
        rng.shuffle(group)
        ordered.extend(group)

    bank = {
        "exam": "SY0-701",
        "version": "V7",
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "questions": [
            {k: q[k] for k in (
                "qid", "set", "domain", "objective", "difficulty",
                "stem", "options", "answer", "explanation", "takeaway",
            )}
            for q in ordered
        ],
    }

    # Post-merge audits
    dist = Counter(q["answer"] for q in bank["questions"])
    per_set = {
        s: Counter(q["answer"] for q in bank["questions"] if q["set"] == s)
        for s in "ABCD"
    }
    per_dom = Counter(q["domain"] for q in bank["questions"])
    per_obj = Counter(q["objective"] for q in bank["questions"])
    diffs = Counter(q["difficulty"] for q in bank["questions"])

    for s, c in per_set.items():
        counts = [c.get(i, 0) for i in range(4)]
        if max(counts) - min(counts) > 1:
            fail(f"set {s} answer key not balanced: {dict(c)}")
    if dict(per_dom) != {"1.0": 24, "2.0": 44, "3.0": 36, "4.0": 56, "5.0": 40}:
        fail(f"domain totals wrong: {dict(per_dom)}")

    out = DATA / "bank.json"
    out.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n")
    raw = out.read_text()

    print("OK bank built")
    print(f"questions: {len(bank['questions'])}")
    print(f"domain counts: {dict(sorted(per_dom.items()))}")
    print(f"answer key overall: {dict(sorted(dist.items()))}")
    print(f"answer key per set: { {s: dict(sorted(c.items())) for s, c in per_set.items()} }")
    print(f"difficulty: {dict(diffs)}")
    print(f"2.5 mitigation count: {per_obj.get('2.5', 0)}")
    print(f"questions per objective: {dict(sorted(per_obj.items(), key=lambda kv: tuple(map(int, kv[0].split('.'))))) }")
    print(f"wrote {out} ({len(raw.encode())} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
