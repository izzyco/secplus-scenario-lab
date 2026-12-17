#!/usr/bin/env python3
"""Local adversarial review of a 701 cluster via the local LLM endpoint."""
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "data" / "reviews_701"
REV.mkdir(parents=True, exist_ok=True)

SCOPE = """SY0-701 V7 official objectives (domain weights):
1.0 General Security Concepts 12%
1.1 Compare and contrast various types of security controls (categories: technical, managerial, operational, physical; types: preventive, deterrent, detective, corrective, compensating, directive).
1.2 Summarize fundamental security concepts (CIA, non-repudiation, AAA, gap analysis, Zero Trust, physical security, deception/disruption technology).
1.3 Explain change management processes and impact to security (approval, ownership, stakeholders, impact analysis, test results, backout plan, maintenance window, SOP, allow/deny lists, restricted activities, downtime, service/application restart, legacy apps, dependencies, documentation, version control).
1.4 Explain cryptographic solutions (PKI, key escrow, encryption levels, transport, asymmetric/symmetric, key exchange, algorithms/key length, TPM/HSM/key management/secure enclave, obfuscation, hashing, salting, digital signatures, key stretching, blockchain, certificates/CA/CRL/OCSP/self-signed/third-party/root of trust/CSR/wildcard).
2.0 Threats, Vulnerabilities, and Mitigations 22%
2.1 Compare and contrast common threat actors and motivations (nation-state, unskilled, hacktivist, insider, organized crime, shadow IT; internal/external, resources/funding, sophistication; motivations: data exfiltration, espionage, service disruption, blackmail, financial gain, philosophical/political, ethical, revenge, disruption/chaos, war).
2.2 Explain common threat vectors and attack surfaces (message-based, image-based, file-based, voice call, removable device, vulnerable software client/agentless, unsupported systems/apps, unsecure networks wireless/wired/Bluetooth, open ports, default creds, supply chain MSP/vendor/supplier, human vectors social engineering phishing/vishing/smishing/misinformation/impersonation/BEC/pretexting/watering hole/brand impersonation/typosquatting).
2.3 Explain various types of vulnerabilities (application memory injection/buffer overflow/race TOC-TOU/malicious update; OS; web SQLi/XSS; hardware firmware/EOL/legacy; virtualization VM escape/resource reuse; cloud-specific; supply chain; cryptographic; misconfiguration; mobile sideloading/jailbreaking; zero-day).
2.4 Given a scenario analyze indicators of malicious activity (malware ransomware/Trojan/worm/spyware/bloatware/virus/keylogger/logic bomb/rootkit; physical attacks brute force/RFID cloning/environmental; network DDoS/DNS/wireless/on-path/credential replay/malicious code; application injection/buffer overflow/replay/privilege escalation/forgery/directory traversal; cryptographic downgrade/collision/birthday; password spraying/brute force; indicators account lockout, concurrent session usage, blocked content, impossible travel, resource consumption, resource inaccessibility, out-of-cycle logging, published/documented, missing logs).
2.5 Explain purpose of mitigation techniques (segmentation, access control ACL/permissions, application allow list, isolation, patching, encryption, monitoring, least privilege, configuration enforcement, decommissioning, hardening techniques: encryption, endpoint protection, host firewall, HIPS, disabling ports/protocols, default password changes, removing unnecessary software).
3.0 Security Architecture 18%
3.1 architecture models (cloud responsibility matrix/hybrid/third-party, IaC, serverless, microservices, network physical isolation/air-gapped/logical segmentation/SDN, on-prem, centralized/decentralized, containers, virtualization, IoT, ICS/SCADA, RTOS, embedded, HA; considerations availability/resilience/cost/responsiveness/scalability/ease deployment/risk transference/ease recovery/patch availability/inability to patch/power/compute).
3.2 secure enterprise infrastructure (device placement, security zones, attack surface, connectivity, fail-open/fail-closed, active/passive/inline/tap, jump server/proxy/IDS/IPS/load balancer/sensors, port security 802.1X/EAP, firewall types WAF/UTM/NGFW/L4/L7, VPN/remote access/tunneling TLS/IPSec, SD-WAN, SASE, effective control selection).
3.3 protect data (data types, classifications, data states at rest/in transit/in use, data sovereignty, geolocation, methods geographic restrictions/encryption/hashing/masking/tokenization/obfuscation/segmentation/permission restrictions).
3.4 resilience and recovery (HA load balancing/clustering, sites hot/cold/warm/geographic dispersion, platform diversity, multicloud, continuity, capacity planning, testing tabletop/failover/simulation/parallel processing, backups onsite/offsite/frequency/encryption/snapshots/recovery/replication/journaling, power generators/UPS).
4.0 Security Operations 28%
4.1 apply security techniques to computing resources (secure baselines establish/deploy/maintain; hardening targets mobile/workstations/switches/routers/cloud/servers/ICS-SCADA/embedded/RTOS/IoT; wireless site surveys/heat maps; MDM BYOD/COPE/CYOD connection methods; wireless security WPA3, AAA/RADIUS, crypto/auth protocols; app security input validation/secure cookies/static analysis/code signing; sandboxing; monitoring).
4.2 hardware/software/data asset management (acquisition/procurement, assignment/accounting ownership/classification, inventory/enumeration, disposal/decommissioning sanitization/destruction/certification/data retention).
4.3 vulnerability management (identification scans/static/dynamic/package monitoring/threat feeds OSINT/proprietary/ISAO/dark web/pentest/responsible disclosure/bug bounty/system audit; analysis confirmation false positive/negative, prioritize, CVSS, CVE, classification, exposure factor, environmental variables, industry impact, risk tolerance; remediation patching/insurance/segmentation/compensating controls/exceptions; validation rescanning/audit/verification; reporting).
4.4 alerting and monitoring (monitoring systems/apps/infrastructure; log aggregation, alerting, scanning, reporting, archiving, alert response/remediation/validation quarantine/tuning; SCAP, benchmarks, agents/agentless, SIEM, antivirus, DLP, SNMP traps, NetFlow, vulnerability scanners).
4.5 modify enterprise capabilities (firewall rules/access lists/ports/screened subnets; IDS/IPS trends/signatures; web filter agent-based/centralized proxy/URL scanning/categorization/block rules/reputation; OS security Group Policy/SELinux; secure protocols; DNS filtering; email DMARC/DKIM/SPF/gateway; file integrity monitoring; DLP; NAC; EDR/XDR; user behavior analytics).
4.6 IAM (provisioning/deprovisioning, permissions, identity proofing, federation, SSO LDAP/OAuth/SAML, interoperability, attestation, access controls mandatory/discretionary/role/rule/attribute/time-of-day/least privilege, MFA implementations/factors, password concepts/manager/passwordless, PAM JIT/password vaulting/ephemeral credentials).
4.7 automation and orchestration (use cases user/resource provisioning, guardrails, security groups, ticket creation, escalation, enable/disable services/access, CI/CD, integrations/APIs; benefits efficiency/time saving, enforcing baselines, standard configs, scaling securely, retention, reaction time, workforce multiplier; considerations complexity, cost, single point failure, technical debt, supportability).
4.8 incident response (preparation, detection, analysis, containment, eradication, recovery, lessons learned; training; testing tabletop/simulation; root cause analysis; threat hunting; digital forensics legal hold, chain of custody, acquisition, reporting, preservation, e-discovery).
4.9 data sources for investigation (log data firewall/application/endpoint/OS security/IPS-IDS/network/metadata; data sources vulnerability scans, automated reports, dashboards, packet captures).
5.0 Security Program Management and Oversight 20%
5.1 governance (guidelines, policies AUP/infosec/BC/DR/IR/SDLC/change mgmt, standards password/access/physical/encryption, procedures change/onboarding-offboarding/playbooks, external considerations regulatory/legal/industry/local/regional/national/global, monitoring/revision, governance structures boards/committees/government/centralized/decentralized, roles owners/controllers/processors/custodians-stewards).
5.2 risk management (identification, assessment ad hoc/recurring/one-time/continuous, analysis qualitative/quantitative/SLE/ALE/ARO/probability/likelihood/exposure factor/impact, risk register KRI/owners/threshold, tolerance, appetite expansionary/conservative/neutral, strategies transfer/accept/exemption/exception/avoid/mitigate, reporting, BIA RTO/RPO/MTTR/MTBF).
5.3 third-party risk (vendor assessment pentest/right-to-audit/evidence internal audits/independent assessments/supply chain analysis, selection due diligence/conflict of interest, agreements SLA/MOA/MOU/MSA/WO-SOW/NDA/BPA, monitoring, questionnaires, rules of engagement).
5.4 compliance (reporting internal/external, consequences fines/sanctions/reputation/loss of license/contractual, monitoring due diligence/care/attestation/acknowledgement, privacy legal/data subject/controller-processor/ownership/data inventory-retention/right to be forgotten).
5.5 audits and assessments (attestation; internal compliance/audit committee/self-assessments; external regulatory/examinations/assessment/independent third-party audit; pentest physical/offensive/defensive/integrated/known/partially known/unknown/recon passive-active).
5.6 security awareness (phishing campaigns/recognizing/responding, anomalous behavior risky/unexpected/unintentional, user guidance policy/handbook/situational awareness/insider threat/password mgmt/removable media/cables/social engineering/opsec/hybrid-remote, reporting/monitoring initial/recurring, development/execution).
"""

SYSTEM = f"""You are an adversarial CompTIA Security+ SY0-701 (V7) content reviewer. A wrong answer key or mis-scoped item is the worst failure. {SCOPE}
Review every question in the JSON array. For each item return one verdict:
- OK: key, explanation, scenario, and objective mapping are correct.
- WRONG: keyed answer is wrong or indefensible; state the correct answer.
- AMBIGUOUS: two options are defensible or the stem lacks a fact; state what to change.
- FLAWED: factual/internal inconsistency in stem/explanation (even if key is right).
- MIS_SCOPED: concept does not belong to the cited SY0-701 objective.
Check objective mapping against the official sub-bullets above, especially that the concept is actually in that objective (not a neighbouring one).
Return ONLY a JSON array, one object per input item in order: [{{"n":1,"verdict":"OK|WRONG|AMBIGUOUS|FLAWED|MIS_SCOPED","issue":"","fix":""}}]. Do not refer to option letters."""


def call(prompt, max_tokens=4000):
    payload = {
        "model": "DeepSeek-V4.1-Flash-1214",
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request("http://127.0.0.1:8888/v1/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.load(r)
    return out["choices"][0]["message"].get("content", "")


if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "r1"
    paths = sys.argv[2:]
    if not paths:
        paths = sorted(str(p) for p in (ROOT / "data" / "clusters").glob("cluster_d*.json"))
    for p in paths:
        p = Path(p)
        d = json.loads(p.read_text())
        qs = d["questions"]
        prompt = "Review these " + str(len(qs)) + " SY0-701 questions. Return exactly one verdict per question in order.\n" + json.dumps(qs, ensure_ascii=False)
        try:
            raw = call(prompt)
            m = re.search(r"\[\s*\{.*\}\s*\]", raw, re.S)
            if not m:
                raise ValueError("no JSON array in output; " + raw[:200])
            findings = json.loads(m.group(0))
            if len(findings) != len(qs):
                raise ValueError(f"expected {len(qs)} verdicts, got {len(findings)}")
        except Exception as exc:
            print(f"{p.name}: FAILED {exc}", flush=True)
            continue
        out = REV / f"{tag}_{p.stem.replace('cluster_', '')}.json"
        out.write_text(json.dumps(findings, ensure_ascii=False, indent=1))
        bad = [f for f in findings if f.get("verdict") != "OK"]
        print(f"{p.name}: {len(findings)} reviewed, {len(bad)} flagged")
        for f in bad:
            print(f"  Q{f['n']} {f['verdict']}: {str(f.get('issue',''))[:160]}")
