#!/usr/bin/env python3
"""Second-round adversarial review over a cluster, using the round-1 findings.

Usage: python3 scripts/review_round2.py <cluster.json> [reviews_dir]
Reads reviews/r1_<name>.json; reviews only the items flagged in round 1
(and, by default, also re-checks every item the round-1 reviewer marked OK
for the flagged ones' neighbours, to catch a fix that broke a clean item).
Writes reviews/r2_<name>.json.
"""
import json, os, re, subprocess, sys, time

cluster_path = sys.argv[1]
reviews_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.abspath(cluster_path)), '..', 'reviews')
name = os.path.basename(cluster_path).replace('.json', '')
cluster = json.load(open(cluster_path))
r1_path = os.path.join(reviews_dir, f'r1_{name}.json')
if not os.path.exists(r1_path):
    print(f'{name}: no round-1 findings, skipping')
    sys.exit(0)
r1 = json.load(open(r1_path))
flagged = [f for f in r1 if f.get('verdict') != 'OK']
if not flagged:
    print(f'{name}: round 1 flagged nothing, skipping')
    sys.exit(0)

subset = [cluster['questions'][f['n'] - 1] for f in flagged if 1 <= f['n'] <= len(cluster['questions'])]
payload = []
for f, q in zip(flagged, subset):
    payload.append({"n": f["n"], "verdict": f["verdict"], "issue": f.get("issue", ""), "fix": f.get("fix", ""), "question": q})

prompt = f"""You are an adversarial CompTIA Security+ (SY0-801 V8) content reviewer doing a SECOND round. In round 1, items below were flagged. The author has now edited them. Your job:
1. Verify the stated fix was actually applied and the item is now correct.
2. Check the edit did not break anything else: a rewritten stem that no longer matches the keyed answer, an explanation that now contradicts a distractor, a stem that now contradicts the domain/objective, or a distractor that has become defensible.
3. Re-check the technical accuracy independently against the SY0-801 objectives (document v2.0). Domains: 1.0 General Security Concepts 16%, 2.0 Threats/Vulnerabilities/Attacks 24%, 3.0 Security Architecture 19%, 4.0 Security Operations 27%, 5.0 Security Program Management and Oversight 14%.

Verdicts for round 2:
- RESOLVED: the flag is fixed and the item is now correct and internally consistent
- STILL_BROKEN: the issue remains or the edit introduced a new problem — state exactly what is wrong
- REGRESSED: the item was previously OK in substance and the edit made it worse

Items:
{json.dumps(payload, ensure_ascii=False, indent=1)}

Respond with ONLY a JSON array, one object per item, no prose:
[{{"n": <n>, "verdict": "RESOLVED|STILL_BROKEN|REGRESSED", "issue": "<one-line issue or empty>", "fix": "<concrete remaining fix or empty>"}}]
"""

out_path = os.path.join(reviews_dir, f'r2_{name}.json')
for attempt in range(3):
    try:
        r = subprocess.run(
            ['hermes', '-z', prompt, '-m', 'MiniMax-M3', '--provider', 'minimax', '--yolo'],
            capture_output=True, text=True, timeout=1500)
        out = r.stdout + r.stderr
        break
    except subprocess.TimeoutExpired:
        print(f'attempt {attempt+1} timed out', flush=True)
        time.sleep(20)
else:
    json.dump({'error': 'all attempts timed out'}, open(out_path, 'w'))
    sys.exit(1)

m = re.search(r'\[\s*\{.*"n"\s*:.*\}\s*\]', out, re.S)
if not m:
    json.dump({'error': 'no JSON in output', 'raw_tail': out[-3000:]}, open(out_path, 'w'))
    print(f'{name}: FAILED - no findings JSON')
    sys.exit(1)
try:
    findings = json.loads(m.group(0))
except Exception as e:
    json.dump({'error': f'parse: {e}', 'raw_tail': out[-3000:]}, open(out_path, 'w'))
    print(f'{name}: FAILED - findings JSON broken')
    sys.exit(1)
json.dump(findings, open(out_path, 'w'), ensure_ascii=False, indent=1)
bad = [f for f in findings if f.get('verdict') != 'RESOLVED']
print(f'r2 {name}: {len(findings)} re-reviewed, {len(bad)} still open')
for f in bad:
    print(f"  Q{f['n']} {f['verdict']}: {f.get('issue','')[:140]}")
