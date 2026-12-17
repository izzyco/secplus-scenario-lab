#!/usr/bin/env python3
"""Generate the 35 new SY0-701 gap questions from the local model. Writes data/new_701.json."""
import json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "new_701.json"

SYSTEM = """You write original CompTIA Security+ SY0-701 practice questions. Every item must be a workplace scenario, not a definition recall. Do not copy real exam items or braindumps.
Return ONLY a JSON array, no markdown fences, no prose. Each object:
{
  "objective": "1.4",
  "difficulty": "easy|medium|hard",
  "stem": "35-95 word scenario ending in a question",
  "options": ["four unique plausible options, no letter prefixes, no all/none of the above"],
  "answer": 0,
  "explanation": "2-4 sentences. Explain why the correct answer fits the scenario and explicitly why each of the other three fails. Never refer to options by letter or number.",
  "takeaway": "one crisp sentence"
}
Rules: use a realistic role, industry, observation, and decision. Vary industries and names (use roles, no real companies). Exactly one best answer; distractors must be plausible but clearly inferior. Map each item to the stated objective's sub-topics only. Avoid duplicating the listed already-covered topics."""

BATCHES = [
    ("A", [
        {"objective": "1.4", "count": 1, "topic": "Blockchain / open public ledger: a multi-party provenance or custody ledger where no central authority should be able to rewrite entries. Use a non-financial example."},
        {"objective": "1.4", "count": 1, "topic": "Key stretching: slowing offline cracking of stolen password hashes with an adaptive/key-stretching password hashing function (e.g., PBKDF2/bcrypt/Argon2). Do not use the word 'salt' as the answer."},
        {"objective": "3.2", "count": 1, "topic": "Port security with 802.1X/EAP: a wired switch port must authenticate devices before network access; a rogue device plugged into a wall jack."},
        {"objective": "3.2", "count": 1, "topic": "Network appliance placement/selection: jump server or bastion for administrative access to a segmented zone, or inline IPS vs tap/monitor; choose one concrete scenario."},
    ]),
    ("B", [
        {"objective": "2.4", "count": 1, "topic": "Indicator: impossible travel — the same account authenticates from two distant cities within minutes."},
        {"objective": "2.4", "count": 1, "topic": "Indicator: concurrent session usage — one account active from two devices/geographies at once."},
        {"objective": "2.4", "count": 1, "topic": "Indicator: out-of-cycle logging or missing logs — security logs stop for a host or are cleared outside normal rotation."},
        {"objective": "2.4", "count": 1, "topic": "Indicator: resource consumption/inaccessibility — endpoint or server CPU/disk/network spikes while files become inaccessible."},
    ]),
    ("C", [
        {"objective": "2.5", "count": 1, "topic": "Application allow list: a hospital wants only approved executables to run on clinical workstations."},
        {"objective": "2.5", "count": 1, "topic": "Isolation/sandboxing: a suspicious PDF must be opened safely without risking a workstation."},
        {"objective": "2.5", "count": 1, "topic": "Patching: an internet-facing service has a vendor fix; patch scheduling and the mitigation purpose."},
        {"objective": "2.5", "count": 1, "topic": "Configuration enforcement: a server baseline drifts when a developer changes a setting; enforce the approved configuration."},
        {"objective": "2.5", "count": 1, "topic": "Hardening techniques: disabling unnecessary ports/services, changing default passwords, removing unnecessary software, host firewall, endpoint protection."},
        {"objective": "2.5", "count": 1, "topic": "Monitoring or decommissioning: choose ONE — central monitoring as a mitigation, or decommissioning an unsupported system. Pick one concrete scenario."},
    ]),
    ("D", [
        {"objective": "4.1", "count": 1, "topic": "Secure baselines: establish/deploy/maintain a secure baseline for a fleet of servers or cloud workloads."},
        {"objective": "4.1", "count": 1, "topic": "Mobile solutions: MDM with BYOD/COPE/CYOD deployment model and a policy requirement (wipe, container, etc.)."},
        {"objective": "4.1", "count": 1, "topic": "Wireless security: WPA3 and AAA/RADIUS/802.1X for enterprise Wi-Fi; legacy WPA2-PSK or open SSID is offered as a distractor."},
        {"objective": "4.1", "count": 1, "topic": "Wireless site survey/heat map: planning AP placement and coverage for a warehouse before deployment."},
        {"objective": "4.1", "count": 1, "topic": "Application security: input validation, secure cookies, static code analysis, or code signing for a web application."},
        {"objective": "4.1", "count": 1, "topic": "Sandboxing (or hardening an IoT/embedded/RTOS target): detonating an untrusted file or isolating an untrusted workload."},
    ]),
    ("E", [
        {"objective": "4.5", "count": 1, "topic": "DNS filtering: blocking or logging resolution of malicious domains, preventing malware command-and-control."},
        {"objective": "4.5", "count": 1, "topic": "File integrity monitoring: alerting when critical system or web files change unexpectedly."},
    ]),
    ("F", [
        {"objective": "5.1", "count": 1, "topic": "Governance roles/responsibilities: owners vs controllers vs processors vs custodians/stewards for a dataset."},
        {"objective": "5.1", "count": 1, "topic": "Governance structure or monitoring/revision: a security steering committee, or a policy that must be reviewed and revised on a schedule."},
        {"objective": "5.2", "count": 1, "topic": "Risk assessment cadence/type: ad hoc, recurring, one-time, or continuous; or qualitative vs quantitative analysis."},
        {"objective": "5.2", "count": 1, "topic": "Business impact analysis metrics: RTO, RPO, MTTR, or MTBF applied to a specific service outage."},
        {"objective": "5.3", "count": 1, "topic": "Vendor selection due diligence and conflict of interest: choosing a vendor when an executive has a financial interest."},
        {"objective": "5.3", "count": 1, "topic": "Agreement types: MOA, MOU, NDA, BPA or MSA, and when a lightweight agreement is appropriate."},
        {"objective": "5.3", "count": 1, "topic": "Vendor monitoring/questionnaires/rules of engagement: proof of ongoing controls for a critical SaaS supplier."},
    ]),
    ("G", [
        {"objective": "5.4", "count": 1, "topic": "Compliance monitoring/attestation: acknowledgement of policy or attestation that controls operate; or a consequence of non-compliance."},
        {"objective": "5.5", "count": 1, "topic": "Internal audit or self-assessment vs external regulatory examination: who performs it and what it produces."},
        {"objective": "5.5", "count": 1, "topic": "Penetration testing type or reconnaissance: passive vs active recon, or known/partially known/unknown environment."},
        {"objective": "5.6", "count": 1, "topic": "Phishing campaign and reporting: designing a campaign and measuring reporting/responses."},
        {"objective": "5.6", "count": 1, "topic": "Anomalous behavior recognition: risky, unexpected, or unintentional behavior by a user."},
        {"objective": "5.6", "count": 1, "topic": "User guidance/training: hybrid or remote work, removable media/cables, operational security, or password management."},
    ]),
]

def call(prompt):
    payload = {
        "model": "DeepSeek-V4.1-Flash-1214",
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.35,
        "max_tokens": 8000,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request("http://127.0.0.1:8888/v1/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.load(r)
    ch = out["choices"][0]
    return ch["message"].get("content") or ""

def parse_array(raw):
    raw = raw.strip()
    m = re.search(r"\[\s*\{.*\}\s*\]", raw, re.S)
    if not m:
        raise ValueError("no JSON array in response")
    return json.loads(m.group(0))

all_new = []
seen = set()
partial = ROOT / "data" / "new_701_partial.json"
for tag, specs in BATCHES:
    prompt = "Write the following items. Return a single JSON array with exactly " + str(sum(s['count'] for s in specs)) + " items, one per requested topic, in the same order.\n" + json.dumps(specs, ensure_ascii=False, indent=1)
    for attempt in range(4):
        try:
            raw = call(prompt)
            arr = parse_array(raw)
            if len(arr) != sum(s["count"] for s in specs):
                raise ValueError(f"expected {sum(s['count'] for s in specs)} items, got {len(arr)}")
            for item in arr:
                need = {"objective", "difficulty", "stem", "options", "answer", "explanation", "takeaway"}
                if need - set(item):
                    raise ValueError(f"missing keys {need - set(item)}")
                if not isinstance(item["options"], list) or len(item["options"]) != 4 or any(not isinstance(o, str) or not o.strip() for o in item["options"]):
                    raise ValueError(f"bad options: {item.get('options')!r}")
                if not isinstance(item["answer"], int) or not 0 <= item["answer"] <= 3:
                    raise ValueError(f"bad answer: {item.get('answer')!r}")
            # force objective values according to request order
            k = 0
            for s in specs:
                for _ in range(s["count"]):
                    arr[k]["objective"] = s["objective"]
                    k += 1
            break
        except Exception as exc:
            print(f"{tag} attempt {attempt+1} failed: {exc}", flush=True)
            time.sleep(2)
    else:
        print(f"{tag}: FAILED")
        sys.exit(1)
    all_new.extend(arr)
    partial.write_text(json.dumps(all_new, ensure_ascii=False, indent=1) + "\n")
    print(f"{tag}: {len(arr)} items OK")
    time.sleep(0.5)

OUT.write_text(json.dumps(all_new, ensure_ascii=False, indent=1) + "\n")
print(f"wrote {OUT} ({len(all_new)} items)")
for item in all_new:
    print(f"{item['objective']} {item['difficulty']:6} | {item['stem'][:95]}")
