#!/usr/bin/env python3
"""Refactor the 200-question bank from SY0-801 (V8) to SY0-701 (V7).

Reads data/bank.json (801 source), data/new_701.json (35 new items),
applies the 701 objective mapping, drops out-of-scope items, adds new items,
balances sets to 701 domain weights (12/22/18/28/20), and rewrites:
  data/clusters/cluster_d*.json
  data/assignments.json
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OLD_BANK = DATA / "bank.json"
NEW_FILE = DATA / "new_701.json"
scratch = Path.home() / ".hermes" / "cache" / "scratch"
scratch.mkdir(parents=True, exist_ok=True)

# backup the 801 bank outside the repo before rewriting
backup = scratch / "secplus_bank_801.json"
if OLD_BANK.exists() and not backup.exists():
    shutil.copy2(OLD_BANK, backup)

old = json.loads(OLD_BANK.read_text())["questions"]
old_by_id = {q["qid"]: q for q in old}
new = json.loads(NEW_FILE.read_text())

# ---------- 701 mapping of retained old questions ----------
RETAIN = {
    "1.1": ["e706d3ff2a", "8f67993f1f", "cd6ebe36ce", "fc49dd9d1a", "45e3b44fb9", "98711f035a", "a9a3bd6ecc"],
    "1.2": ["e146ca8897", "04b023a5a4", "6c19cf7e3c", "3d4df4286f", "afdbac7f1b", "2fddf0db1e"],
    "1.3": ["b2e3e364b9", "55d549e21b", "c84acf003a", "c610200007"],
    "1.4": ["c80ad36b7e", "abd22e3bcb", "8da12d5d9e", "d44bd65f41", "3de76dd237"],
    "2.1": ["32f1d0bd34", "0dc76d4de2", "3bc06dcb5e", "cf60b4ed6d", "05cf65e857", "042c20074b", "48ef1fc8d5", "3ba25da800", "96590a1a62"],
    "2.2": ["241314b1b7", "7132cfef6e", "cc7e55a3e8", "e1a88f1ccf", "d6ca958c33", "de26429b82", "6c4e0a0001", "1bebedc7f3"],
    "2.3": ["4d040a88c4", "9d46bf7de9", "69ca138dfe", "08d3f387f8", "4a8937e497", "7e07dfd4b2", "103264638f"],
    "2.4": ["c231dc9541", "eb4c929836", "d8b1fbee82", "83ddce8236", "2fe7485ae7", "c22396c423", "bf84ac7b3f", "fc3f0a228d"],
    "2.5": ["7eed8a9f3d", "abf493dcab"],
    "3.1": ["38e47a3b02", "368124d77d", "3d48f254a6", "b0ea0bb2f3", "1e10c3e110", "dc55a15dfc", "e005bbea95", "f67ce9a798"],
    "3.2": ["718e52f465", "d32b190c42", "2e27ab5276", "49ee879d96", "298b8a1445", "689a9a67df", "cdcae7423b", "b88310c1ec"],
    "3.3": ["750e84d5cb", "d71a78dc7c", "c56a7b0fb3", "15eeeb3474", "08c386289a", "cc411653ee", "94f28c181e"],
    "3.4": ["495f7caea7", "a93077074d", "aa32ca57a1", "fd74a4c7c5", "fd1c6da463", "c7614d1f6b", "63a51fd01c", "fc1c56ad30"],
    "4.1": ["f00c6bc53e", "8a15f339c3"],
    "4.2": ["0d077b2841", "cbd640c6c1", "bc0e11e1f4", "90bf207223"],
    "4.3": ["38b6e40898", "85cf9e5fcf", "ff0d33ce80", "99284cbf79", "d0d8c1dffc", "4da44579d3", "ef71843f34", "e8391963fe"],
    "4.4": ["fa28c03f0c", "22f3b16513", "dca50c1225", "4ece6b2da8"],
    "4.5": ["e0bf7567c0", "638af61291", "85aeddac3a", "0d04863ed3", "b844e038a2", "700822422b"],
    "4.6": ["67e6990344", "7f4f1dbebe", "6aca1ede49", "c1cc6c3818", "1bfb3c2880", "12334c3852", "e8f2f70cc3", "e200ad49f6"],
    "4.7": ["2bc75b1496", "a06cd3cf22", "0cdbd8cc59", "dc10d184eb"],
    "4.8": ["5055082716", "f64ae3b294", "043de05ba4", "3db5b1f63a", "66b5c755ae", "2bfc4bc0c7", "2800c37680", "9be5539f5a"],
    "4.9": ["c55891ba5b", "26f8771fe6", "e02714903b", "0f590a9b99"],
    "5.1": ["f745c5cdc4", "30174c7caa", "7112320731", "57457e6851", "8796cb29c2"],
    "5.2": ["7ced3f1317", "e1061898ad", "5f1f177846", "524413cda1", "32e4e4719a"],
    "5.3": ["c669b7523e", "516edcfd9e", "7c7e3bb0ee", "40631e1b8e"],
    "5.4": ["ac083f89ef", "59ecca31f0"],
    "5.5": ["e2beeaedb6", "14b9f462f3", "2ace9e902c", "73d87e0117"],
    "5.6": ["5ea2c8a88f", "7e54df2b07", "66dfd9a973", "e6246d1f93", "3e750fe653"],
}

# ---------- edits for 701 alignment ----------
# Remove V8-only terms (CSPM, SSE) from retained items and recast them to V7 concepts.
OVERRIDES = {
    "f00c6bc53e": {
        "options": [
            "A web application firewall in front of the customer portal",
            "A cloud configuration baseline check integrated into the Terraform pipeline that blocks any plan introducing public bucket access and alerts on drift",
            "A host-based vulnerability scanner on application servers",
            "An annual third-party penetration test",
        ],
        "explanation": "A cloud configuration baseline check evaluates Terraform and deployed cloud configuration against an approved secure baseline, blocking public-access settings before merge and alerting on drift afterward. A host-based scanner inspects server packages rather than storage permissions, a web application firewall protects application requests but cannot correct a public object access control list, and an annual penetration test samples the environment too late and too infrequently to prevent this recurring merge mistake.",
        "takeaway": "Check infrastructure as code and cloud configuration against an approved baseline so misconfigured storage is caught before deployment.",
    },
    "8a15f339c3": {
        "options": [
            "A data loss prevention policy installed on the corporate file shares",
            "A scheduled credentialed vulnerability scan of each account's virtual machines",
            "An agent-based endpoint detection tool deployed to every developer workstation",
            "A cloud configuration baseline scan that continuously checks all accounts for public storage, overly broad IAM roles, and exposed security groups",
        ],
        "explanation": "A cloud configuration baseline scan continuously evaluates cloud settings against security baselines and flags public buckets, overbroad IAM roles, and exposed security groups across accounts. Credentialed virtual machine scanning looks for host vulnerabilities rather than cloud configuration drift, and endpoint detection agents on developer workstations do not inspect cloud control-plane settings. A data loss prevention policy on corporate file shares neither sees cloud storage configurations nor IAM permissions.",
        "takeaway": "Continuously scan cloud accounts against a secure baseline for configuration and permissions drift.",
    },
    "d32b190c42": {
        "options": [
            "Install a hardware web application firewall in the data center to inspect SaaS sessions.",
            "Add a second VPN concentrator at the regional office to increase tunnel throughput.",
            "Deploy a secure access service edge (SASE) that brokers SaaS access with cloud-delivered web filtering and data loss prevention.",
            "Allow split tunneling and rely on endpoint antivirus to inspect SaaS uploads.",
        ],
        "explanation": "A secure access service edge (SASE) delivers secure web gateway, cloud access security broker, and data loss prevention controls from the cloud, matching remote SaaS access without appliances or backhaul. Adding VPN capacity keeps the data center in the path and does not remove the latency bottleneck, while an on-premises web application firewall protects published applications rather than outbound user sessions to SaaS. Split tunneling with only endpoint antivirus removes inline filtering and data loss prevention from SaaS traffic.",
        "takeaway": "Use a SASE platform to apply inline web and data controls to remote SaaS traffic without backhauling through appliances.",
    },
    "689a9a67df": {
        "options": [
            "A secure access service edge (SASE) that inspects remote web and SaaS traffic through a cloud broker",
            "Multifactor authentication on the SaaS HR platform",
            "Full-tunnel VPN from each home PC back to the head office",
            "A stateful firewall installed at every store's edge network",
        ],
        "explanation": "A secure access service edge (SASE) places inspection and policy in a cloud-delivered broker, so remote staff get SaaS and web traffic filtered and logged without backhauling to a store or headquarters. Full-tunnel VPN back to headquarters is the classic pre-SASE design this organization is moving away from, and the stem rules it out by excluding backhauled traffic. A firewall at every store never sees traffic from home. MFA strengthens login but does not inspect uploads or web content.",
        "takeaway": "SASE moves inspection to the cloud edge so home workers get policy without an appliance beside them.",
    },
    "d0d8c1dffc": {
        "options": [
            "Increase the scan frequency on the same IP ranges and suppress host-down alerts",
            "Replace authenticated scans with quarterly external penetration tests",
            "Deploy a configuration management database export that is reviewed once a year",
            "Integrate IP address management with the scanner and reconcile scan targets against the current asset inventory",
        ],
        "explanation": "Integrating IP address management with the scanner and reconciling scan targets against the current asset inventory fixes the root cause: the target list is not following DHCP lease changes. Repeating scans on the same stale ranges keeps missing moved hosts, replacing authenticated scans with external tests reduces coverage further, and a once-a-year export is too slow and does not bind the scan target list to current leases.",
    },
    "0cdbd8cc59": {
        "stem": "A property insurer's IT team has built an automation workflow that triages phishing reports, opens tickets, and drafts vendor notices. During testing the workflow closed a legitimate security ticket on its own and emailed an external vendor without approval. The team wants to keep the automation but prevent unsupervised external actions. What should they implement?",
        "options": [
            "Grant the workflow a standing administrator account so it can resolve tickets end to end",
            "Remove all controls so the workflow can learn faster from production actions",
            "Add approval guardrails for high-impact actions and scope the workflow to least-privilege service accounts",
            "Log the workflow's actions after the fact and rely on yearly reviews",
        ],
        "answer": 2,
        "explanation": "Guardrails that require human approval for high-impact actions and service accounts scoped to least privilege keep the automation useful while preventing it from closing tickets or emailing vendors unsupervised. Removing controls or granting standing administrator rights expands the blast radius of a mistake, and logging after the fact only records damage rather than preventing it.",
        "takeaway": "Automation needs scoped service identities and approval gates for consequential actions.",
    },
    "a06cd3cf22": {
        "stem": "A managed SOC wants to deploy an automation bot that reads alert queues, enriches evidence, and can disable accounts when a high-confidence playbook fires. Analysts worry a false positive could cause a bulk account lockout across clients. What should the SOC team require before enabling the automation?",
        "options": [
            "Store the bot's API key in the alert dashboard code so it is easy to rotate",
            "Let the bot disable accounts automatically because it reduces analyst workload",
            "Restrict the bot to recommendations, require analyst approval for consequential actions, validate outputs, and log every decision",
            "Give the bot domain administrator credentials so it can remediate faster",
        ],
        "answer": 2,
        "explanation": "Before an automation bot can act, restrict it to recommendations, require human approval for consequential actions such as account disablement, validate its outputs, and log decisions so a false positive cannot silently trigger a bulk lockout. Autonomous containment would let one bad rule disable many accounts, embedding the API key in dashboard code exposes a secret, and granting domain administrator rights to the bot creates a high-impact target.",
        "takeaway": "Automation should recommend by default; require human approval and logging before it can take consequential actions.",
    },
    "2bc75b1496": {
        "options": [
            "Deploy the scripts with a shared tenant-admin account so the team can move faster",
            "Give each technician permanent global administrator rights so scripts run without errors",
            "Define scoped automation workflows with least-privilege service identities, approval gates for sensitive actions, logging, and a tested rollback",
            "Replace the scripts with an unapproved third-party tool that carries out user requests without review",
        ],
        "explanation": "Automation should be scoped and guarded with least-privilege service identities, approval gates for sensitive actions such as disabling MFA, full logging, and a tested rollback that limit blast radius. A shared tenant-admin account removes accountability, an unapproved tool acting without review increases the chance of unsafe bulk changes, and permanent global administrator rights for every technician maximize the damage a faulty script can cause.",
    },
    "59ecca31f0": {
        "stem": "A staffing firm signs a contract with a payroll vendor that stores and processes employee data on its behalf. The vendor later asks to send a copy to a cloud analytics subcontractor for product improvement. The staffing firm's legal team says someone must decide whether that purpose is permitted. Which role belongs to the staffing firm in this arrangement?",
        "explanation": "The staffing firm decides why the payroll records are processed and on what terms, which makes it the data controller, so it answers whether the new analytics purpose is allowed. The payroll vendor acts as processor on the firm's instructions. The analytics subcontractor would be a subprocessor engaged by the vendor. The employees are the data subjects whose records are at issue, not the party deciding the purpose.",
    },
    "8f67993f1f": {
        "stem": "A hospital's security office publishes a written rule requiring every clinical workstation to lock after five minutes of inactivity and requires staff to acknowledge the rule. No technical control has been configured yet. Which control type is the written rule itself?",
        "options": [
            "Preventive, because it stops an unattended session from being used",
            "Detective, because it reports when a workstation is left unlocked",
            "Corrective, because it restores the workstation after an incident",
            "Directive, because it establishes required behavior through a policy or rule",
        ],
        "answer": 3,
        "explanation": "A directive control establishes required behavior through policies, rules, or procedures; the written rule tells staff what they must do even though it does not technically lock anything. A preventive control would enforce the lock automatically through configuration, a detective control would identify violations after the fact, and a corrective control would restore a system after damage. Because the rule itself prescribes behavior without blocking or observing anything, directive is the correct type.",
        "takeaway": "Directive controls prescribe required behavior through policies and rules; preventive or detective controls actually enforce or observe it.",
    },
    "cc7e55a3e8": {
        "options": [
            "Network-based vector through a rogue wireless access point",
            "Message-based vector through a credential phishing email",
            "Vulnerable-software vector through a client-based malicious browser extension",
            "Supply chain vector through a compromised SaaS update",
        ],
        "explanation": "A browser extension that can read cookies is malicious client-based software running on the endpoint, which fits the vulnerable-software threat vector and leads to session token theft. There is no evidence of a poisoned SaaS update, a rogue access point, or a phishing email that captured credentials; the extension itself was the entry point.",
        "takeaway": "A malicious browser extension is client-based vulnerable software; extensions that read cookies can steal session tokens.",
    },
    "96590a1a62": {
        "stem": "A retail company's IT team discovers that the marketing department uploaded a customer email list to a personal file-sharing account so a contractor could export campaign graphics. No purchase order, security review, or encryption was involved, and the account uses a shared password. Which threat actor category best describes this situation?",
        "options": [
            "An unskilled external attacker",
            "A hacktivist motivated by ideology",
            "An organized crime group seeking financial gain",
            "Shadow IT, an internal actor using unsanctioned cloud services",
        ],
        "answer": 3,
        "explanation": "Shadow IT is the threat actor category for employees or departments that adopt unapproved technology, which is what marketing did by moving customer data to a personal cloud account without review. The scenario shows no external attacker, ideological motive, or criminal group; the weakness comes from an internal group bypassing IT. Because the actor is inside the organization and using unsanctioned services, shadow IT is the best fit.",
        "takeaway": "Shadow IT is an internal threat actor category: employees using unsanctioned services outside IT's review.",
    },
    "750e84d5cb": {
        "stem": "A payroll administrator at a regional hospital must share a new list of employee salary and bank details with a vendor. Which combination best protects the data while still allowing the vendor to do the work?",
        "options": [
            "Label it confidential or restricted, mask or tokenize bank account numbers, encrypt it in transit, and give the vendor only the minimum access needed",
            "Publish the list on the hospital intranet so employees can verify their own details",
            "Store the list in a spreadsheet protected by a shared password emailed with the file",
            "Encrypt the file and send the decryption key in a separate unencrypted email",
        ],
        "answer": 0,
        "difficulty": "medium",
        "explanation": "Classifying the data as confidential or restricted, masking or tokenizing sensitive fields, encrypting it in transit, and limiting the vendor's access apply protection proportionate to the data and its state. Publishing it on the intranet exposes it widely, a shared password sent with the file gives the vendor no real protection, and emailing a decryption key separately in plaintext exposes the key. The classification and handling match the data type and the vendor's need to process it.",
        "takeaway": "Protect sensitive data with classification, masking or tokenization, encryption, and least-privilege access.",
    },
    "3e750fe653": {
        "stem": "A retail bank's security awareness team wants to prioritize coaching for employees whose behavior is risky or unexpected. It notices a small group repeatedly fails phishing simulations, shares files with personal accounts, and triggers DLP alerts. Which awareness-program practice should the team use?",
        "options": [
            "Disable DLP alerts for employees who complete the annual module",
            "Publish a quarterly newsletter about security policy changes",
            "Increase the frequency of the bank-wide annual awareness module",
            "Anomalous behavior recognition that combines simulation, file-sharing, and DLP signals to target coaching",
        ],
        "answer": 3,
        "difficulty": "medium",
        "explanation": "Anomalous behavior recognition looks for risky, unexpected, or unintentional user behavior and uses signals such as simulation failures, unsafe file sharing, and DLP alerts to prioritize awareness coaching. A bank-wide module ignores individual behavior differences, disabling alerts after course completion removes a detective control, and a newsletter does not identify which employees need help.",
        "takeaway": "Anomalous behavior recognition turns risky or unexpected behavior signals into targeted awareness coaching.",
    },
    "14b9f462f3": {
        "stem": "A hospital's board audit committee receives a formal written statement from management that its access controls operated effectively during the year, signed before an independent audit begins. Which audit concept does the signed management statement represent?",
        "options": [
            "Sampling of provisioning tickets to test approval evidence",
            "Attestation by management about the effectiveness of controls",
            "A penetration test of internet-facing patient systems",
            "A gap analysis comparing current controls with a framework",
        ],
        "answer": 1,
        "difficulty": "easy",
        "explanation": "Attestation is management's formal written representation that controls are designed and operating effectively, which the audit committee can rely on as part of an audit. Sampling involves testing a subset of transactions, a penetration test attempts exploitation of technical weaknesses, and a gap analysis compares current controls against a framework; none of those describes the signed management statement.",
        "takeaway": "Attestation is a formal management assertion about control effectiveness, distinct from sampling, pentesting, or gap analysis.",
    },
    "e8391963fe": {
        "explanation": "CVSS base scores describe technical severity and must be contextualized with exposure and asset criticality, so the internet-facing loan portal carries higher likelihood and impact. Asking the vendor to rescore is not how CVSS works, accepting both because the scores are equal ignores context, and remediating the isolated lab appliance first inverts the risk by protecting a low-likelihood asset. Equal base scores do not make findings unrankable.",
    },
    "2ace9e902c": {
        "stem": "A defense contractor must show that an independent external firm examined its access-review controls and issued an opinion on their effectiveness. The contractor has already completed an internal self-assessment. Which engagement best meets the requirement?",
        "options": [
            "An independent third-party audit",
            "An internal self-assessment performed by the contractor's own staff",
            "A regulatory examination by the government agency that oversees the contractor",
            "A penetration test focused on the contractor's internet-facing web applications",
        ],
        "answer": 0,
        "difficulty": "medium",
        "explanation": "An independent third-party audit is performed by an outside firm that examines the controls and issues an independent opinion, which is what the contractor must demonstrate. An internal self-assessment is performed by the organization's own staff, a regulatory examination is performed by an oversight body, and a penetration test targets technical vulnerabilities rather than providing an opinion on access-review controls.",
        "takeaway": "An independent third-party audit supplies an outside opinion on control effectiveness; self-assessments lack that independence.",
    },
}

# ---------- supported objectives from 701 file ----------
objs = json.loads((DATA / "objectives.json").read_text())
obj_domain = {obj: d["id"] for d in objs["domains"] for obj in d["objectives"]}
domains = [d["id"] for d in objs["domains"]]
domain_short = {d["id"]: d["short"] for d in objs["domains"]}

# ---------- assemble ----------
final = []
for obj, ids in RETAIN.items():
    for qid in ids:
        if qid not in old_by_id:
            print("MISSING OLD QID", obj, qid); sys.exit(1)
        q = json.loads(json.dumps(old_by_id[qid]))
        q["objective"] = obj
        q["domain"] = obj_domain[obj]
        for k, v in OVERRIDES.get(qid, {}).items():
            q[k] = v
        final.append(q)

# add new items
for q in new:
    obj = q["objective"]
    nq = {
        "set": "",
        "domain": obj_domain[obj],
        "objective": obj,
        "difficulty": q["difficulty"],
        "stem": q["stem"],
        "options": q["options"],
        "answer": q["answer"],
        "explanation": q["explanation"],
        "takeaway": q["takeaway"],
    }
    final.append(nq)

# assign qids for new items; old qids preserved when present
for q in final:
    if "qid" not in q or not q["qid"]:
        q["qid"] = hashlib.sha1(q["stem"].encode("utf-8")).hexdigest()[:10]

counts = Counter((q["domain"], q["objective"]) for q in final)
print("Total before set balancing:", len(final))
for d in domains:
    print(d, sum(1 for q in final if q["domain"] == d),
          {o: counts[(d, o)] for o in obj_domain if obj_domain[o] == d})

# ensure unique qid
if len({q["qid"] for q in final}) != len(final):
    print("QID COLLISION"); sys.exit(1)

# ---------- balance sets to 701 domain weights ----------
domain_target_per_set = {"1.0": 6, "2.0": 11, "3.0": 9, "4.0": 14, "5.0": 10}
rng = random.Random(701)
assigned = {s: defaultdict(list) for s in "ABCD"}

for d in domains:
    dq = [q for q in final if q["domain"] == d]
    cap = domain_target_per_set[d]
    by_obj = defaultdict(list)
    for q in dq:
        by_obj[q["objective"]].append(q)
    for lst in by_obj.values():
        rng.shuffle(lst)
    # first one to every set for coverage
    for obj in sorted(by_obj):
        for s in "ABCD":
            if not by_obj[obj]:
                break
            assigned[s][d].append(by_obj[obj].pop())
    # remaining to lowest-count sets under capacity
    for obj in sorted(by_obj):
        for q in by_obj[obj]:
            choices = [s for s in "ABCD" if len(assigned[s][d]) < cap]
            if not choices:
                print("CAPACITY EXCEEDED", d, obj); sys.exit(1)
            s = min(choices, key=lambda x: (len(assigned[x][d]), x))
            assigned[s][d].append(q)
    for s in "ABCD":
        if len(assigned[s][d]) != cap:
            print("CAPACITY MISMATCH", d, s, len(assigned[s][d]), cap); sys.exit(1)

# flatten + assign set letters, shuffle within set for mixed-domain detection practice
for s in "ABCD":
    qs = []
    for d in domains:
        qs.extend(assigned[s][d])
    if len(qs) != 50:
        print("SET SIZE WRONG", s, len(qs)); sys.exit(1)
    rng.shuffle(qs)
    for q in qs:
        q["set"] = s
    assigned[s] = qs

all_final = []
for s in "ABCD":
    all_final.extend(assigned[s])
if len(all_final) != 200:
    print("TOTAL WRONG", len(all_final)); sys.exit(1)

# ---------- write clusters ----------
clusters_dir = DATA / "clusters"
clusters_dir.mkdir(parents=True, exist_ok=True)
for f in clusters_dir.glob("cluster_d*.json"):
    f.unlink()

assignments = {"clusters": {}}
for d in domains:
    dnum = d.split(".")[0]
    for tag, sets in (("ab", "AB"), ("cd", "CD")):
        cid = f"d{dnum}_{tag}"
        qs = [q for s in sets for q in assigned[s] if q["domain"] == d]
        cdict = {
            "cluster": cid,
            "questions": [
                {k: q[k] for k in ("set", "domain", "objective", "difficulty", "stem", "options", "answer", "explanation", "takeaway")}
                for q in qs
            ],
        }
        fn = f"cluster_{cid}.json"
        (clusters_dir / fn).write_text(json.dumps(cdict, ensure_ascii=False, indent=1) + "\n")
        setspec = {}
        for s in sets:
            c = Counter(q["objective"] for q in qs if q["set"] == s)
            setspec[s] = dict(sorted(c.items()))
        assignments["clusters"][cid] = {"file": fn, "sets": setspec}

(DATA / "assignments.json").write_text(json.dumps(assignments, ensure_ascii=False, indent=1) + "\n")
print("Wrote", len(list(clusters_dir.glob('cluster_d*.json'))), "cluster files and assignments.json")
for s in "ABCD":
    c = Counter(q["domain"] for q in assigned[s])
    print("set", s, dict(sorted(c.items())))
PY_END = True
