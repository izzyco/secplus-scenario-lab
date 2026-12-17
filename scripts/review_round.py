#!/usr/bin/env python3
"""One adversarial review round over one SEC+ cluster/bank file.

Usage: python3 scripts/review_round.py <cluster.json> <round_tag> [reviews_dir]
Writes verdicts to <reviews_dir>/<tag>_<name>.json; prints flagged items.
Verdicts: OK / WRONG / AMBIGUOUS / FLAWED, each with issue + fix.
"""
import json, os, re, subprocess, sys, time

cluster_path, tag = sys.argv[1], sys.argv[2]
reviews_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(
    os.path.dirname(os.path.abspath(cluster_path)), '..', 'reviews')
name = os.path.basename(cluster_path).replace('.json', '')
bank = json.load(open(cluster_path))

prompt = f"""You are an adversarial CompTIA Security+ (SY0-801 V8) content reviewer for a practice question bank. You are checking questions written by another author. Be harsh: a wrong answer key on a candidate's study tool is the worst possible failure.

Authoritative source: the official CompTIA Security+ SY0-801 V8 exam objectives, document version 2.0. The five domains and weights are:
1.0 General Security Concepts 16% | 2.0 Threats, Vulnerabilities, and Attacks 24% | 3.0 Security Architecture 19% | 4.0 Security Operations 27% | 5.0 Security Program Management and Oversight 14%
27 objectives: 1.1 security concepts and controls, 1.2 change management, 1.3 cryptographic solutions, 2.1 characteristics of threats and vulnerabilities, 2.2 threat actors and motivations, 2.3 threat vectors and sources, 2.4 types of vulnerabilities and attack surfaces, 2.5 indicators of malicious activity, 2.6 AI threats, 3.1 architecture models, 3.2 secure infrastructure architecture, 3.3 protect data, 3.4 resilience and recovery, 4.1 mitigating controls, 4.2 asset management, 4.3 vulnerability management, 4.4 alerting and monitoring, 4.5 identity and access management, 4.6 automation and orchestration, 4.7 incident response, 4.8 investigation data sources, 5.1 governance/risk/compliance artifacts, 5.2 risk management, 5.3 third-party risk, 5.4 compliance, 5.5 audits and assessments, 5.6 security awareness.

Review EVERY question below. For each:
- Verify the keyed answer is the single defensible best answer under the SY0-801 objectives. If more than one option is defensible, that is AMBIGUOUS.
- Check technical accuracy: protocol names, control types, default ports, algorithm/key-length facts, formulas (SLE = AV x EF, ALE = SLE x ARO), RTO/RPO semantics, ACL ordering, DNS/email header behavior, wireless standards, MFA factor classification, backup/DR concepts, Zero Trust components, and whether the objective number cited actually covers the concept tested.
- Check scope: the concept must be inside the cited objective, not a neighbouring one.
- Check internal consistency: any arithmetic or numbers in the stem must actually be right; timelines must be plausible; the explanation must not misattribute which option is right.
- Check the explanation: it must justify the correct option AND say why each wrong option is wrong. It must NOT refer to options by letter or number.
- Check stem quality: a real workplace scenario, 35-95 words, ending in a question, no real company/person names, no "all of the above".
- Use web search to verify any fact you are not certain about.

Verdicts:
- OK: key, explanation, objective mapping, and scenario are all correct and defensible
- WRONG: key is wrong or indefensible — state the correct answer and why
- AMBIGUOUS: two options defensible, or the stem omits a needed fact — state what to change
- FLAWED: factual error, wrong objective mapping, or internal inconsistency (even if the key is right)

Questions:
{json.dumps(bank, ensure_ascii=False, indent=1)}

Respond with ONLY a JSON array, one object per question, no prose:
[{{"n": <index in the array, 1-based>, "verdict": "OK|WRONG|AMBIGUOUS|FLAWED", "issue": "<one-line issue or empty>", "fix": "<concrete fix or empty>"}}]
"""

os.makedirs(reviews_dir, exist_ok=True)
out_path = os.path.join(reviews_dir, f'{tag}_{name}.json')

for attempt in range(4):
    try:
        r = subprocess.run(
            ['hermes', '-z', prompt, '-m', 'MiniMax-M3', '--provider', 'minimax', '--yolo'],
            capture_output=True, text=True, timeout=1500)
        out = r.stdout + r.stderr
        break
    except subprocess.TimeoutExpired:
        print(f'attempt {attempt+1} timed out', flush=True)
        time.sleep(30)
else:
    json.dump({'error': 'all attempts timed out'}, open(out_path, 'w'))
    sys.exit(1)

m = re.search(r'\[\s*\{.*"n"\s*:.*\}\s*\]', out, re.S)
if not m:
    json.dump({'error': 'no JSON in output', 'raw_tail': out[-3000:]}, open(out_path, 'w'))
    print(f'{name}: FAILED - no findings JSON parsed (raw tail saved)')
    sys.exit(1)
try:
    findings = json.loads(m.group(0))
except Exception as e:
    json.dump({'error': f'parse: {e}', 'raw_tail': out[-3000:]}, open(out_path, 'w'))
    print(f'{name}: FAILED - findings JSON broken'); sys.exit(1)

json.dump(findings, open(out_path, 'w'), ensure_ascii=False, indent=1)
bad = [f for f in findings if f.get('verdict') != 'OK']
print(f'{tag} {name}: {len(findings)} reviewed, {len(bad)} flagged')
for f in bad:
    print(f"  Q{f['n']} {f['verdict']}: {f.get('issue','')[:140]}")
