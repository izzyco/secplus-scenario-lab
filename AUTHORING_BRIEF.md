# Authoring brief — SEC+ Scenario Lab (SY0-801, V8 draft)

> **ARCHIVED.** The site was refactored to **SY0-701 (V7)**. The active source of truth is `data/objectives.json`, `data/clusters/`, and `data/new_701.json`. The SY0-801/V8 details below are kept only as provenance for the original authoring pass.

## Mission
Write original, scenario-based multiple-choice practice questions for CompTIA Security+ SY0-801 (V8). This is an UNOFFICIAL study aid. Do not copy real exam questions, braindumps, or third-party question banks. Every item must be a workplace vignette that asks the candidate to apply a concept, not recall a definition.

Official source of truth: CompTIA Security+ SY0-801 exam objectives, document v2.0 (2025). The 27 objectives and domain weights below are from that document. If a fact is uncertain, stay with the unambiguous core concept and avoid version-specific trivia.

## Deliverable format (strict)
Write ONE JSON file for your assigned cluster. Top-level shape:

```json
{
  "cluster": "<cluster id>",
  "questions": [
    {
      "set": "A",
      "domain": "1.0",
      "objective": "1.1",
      "difficulty": "medium",
      "stem": "Scenario text. Must be 35-95 words and ask for a decision, diagnosis, or next step.",
      "options": ["Plain-text option one", "Plain-text option two", "Plain-text option three", "Plain-text option four"],
      "answer": 2,
      "explanation": "2-4 sentences. Name the correct concept and why it fits this scenario, then explicitly explain why each of the other three options is wrong. Never refer to options by letter or number.",
      "takeaway": "One sentence rule of thumb to remember."
    }
  ]
}
```

Hard rules:
- `set`: exactly `A`, `B`, `C`, or `D` as assigned.
- `domain`: `1.0` through `5.0`.
- `objective`: `1.1` ... `5.6` as assigned.
- `difficulty`: `easy`, `medium`, or `hard`; use roughly 25% easy, 50% medium, 25% hard per cluster.
- `stem`: 35-95 words. A real workplace situation with a role, environment, observation, and a clear question. Every single question must be scenario-based. No pure definition/recall stems such as "Which of the following is an example of...". No real company or person names; use synthetic roles such as "a payroll administrator at a regional hospital".
- `options`: exactly 4 unique, non-empty strings. No letter prefixes ("A)", "A."). Same grammatical style. No "all of the above", "none of the above", "both A and B", or joke distractors. Distractors should be plausible mistakes a candidate would make.
- One unambiguously best answer. The other three must be defensibly wrong in the scenario. Avoid "most correct" ambiguity and avoid two options that could both work.
- `answer`: integer 0-3. Spread correct answers roughly evenly across the four positions in your cluster.
- `explanation`: 2-4 sentences, and it must explain the correct answer plus why each of the three distractors is wrong. Never say "option A/B/C/D". Use the substance of the option.
- `takeaway`: one crisp sentence, no letter references.
- No duplicate or near-duplicate stems, including ones that only swap a company name. Vary industries and roles: healthcare, banking, retail, SaaS, university, manufacturer, energy/OT, logistics, MSP, government contractor, hospital, insurer, e-commerce, etc.
- Avoid trick wording, "gotcha" negatives, and obscure product trivia. If a standard/term has changed names or versions, use the stable concept.
- Keep terminology consistent with the official objectives. Domain 2 is "Threats, Vulnerabilities, and Attacks" (not Mitigations).

## Domain weights and objective counts

| Domain | Weight | Objectives |
|---|---:|---|
| 1.0 General Security Concepts | 16% | 1.1, 1.2, 1.3 |
| 2.0 Threats, Vulnerabilities, and Attacks | 24% | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6 |
| 3.0 Security Architecture | 19% | 3.1, 3.2, 3.3, 3.4 |
| 4.0 Security Operations | 27% | 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8 |
| 5.0 Security Program Management and Oversight | 14% | 5.1, 5.2, 5.3, 5.4, 5.5, 5.6 |

Per-set totals: Set A = 8/12/9/14/7; Set B = 8/12/10/13/7; Set C = 8/12/9/14/7; Set D = 8/12/10/13/7 (domains 1-5).

## Official objective details (use these as the syllabus)

### 1.0 General Security Concepts
- **1.1 Explain security concepts and controls.** Defense in depth; CIA; AAA; non-repudiation; Zero Trust principles; least privilege; control categories (technical/logical, managerial/administrative, physical/environmental, operational) and types (preventive, deterring, corrective, detective, compensating, directive).
- **1.2 Given a scenario, demonstrate the impact of change management processes on security.** CAB/approval, ownership, stakeholders, impact analysis, test results, backout planning, fail forward, maintenance window, SOPs; allow/deny lists, restricted activities, downtime, service/application restart, legacy apps, dependencies; documentation updates; version control.
- **1.3 Explain the importance of using appropriate cryptographic solutions.** PKI public/private keys, key escrow; certificates, CAs, CRL, OCSP, self-signed, third-party, root of trust, CSR, wildcard; encryption protocols, symmetric/asymmetric, levels (full disk, partition, file, volume, database, record), transport/communication, key exchange, algorithms, key length; digital signatures; salting; hashing; tools; obfuscation.

### 2.0 Threats, Vulnerabilities, and Attacks
- **2.1 Explain characteristics of threats and vulnerabilities.** Threat feeds, likelihood, impact, intelligence sources, threat life cycle; vulnerability scoring (CVSS), prioritization, vulnerability types, CVE.
- **2.2 Describe common threat actors and motivations.** Actors: organized crime, terrorist, unskilled, hacktivist, insider, accidental/unintentional, competitor, state-sponsored; motivations: financial, influence, IP, notoriety, espionage, fear/chaos, extortion, curiosity, revenge, ideological, political, ethical; attributes: internal/external, resources/funding, sophistication.
- **2.3 Describe threat vectors and sources.** APT; message-based (email, SMS, RCS, IM, collaboration); image-based (QR, embedded content, CAPTCHA); attachment-based (macros, RTF, PDF); browser-based (extensions, JavaScript, password managers, cookies, session tokens); network-based (infrastructure/virtualized devices, session keys); remote access (RDP, VNC, VPN); endpoint-based (mobile, workstation, server, tablet, trusted device, built-in/living-off-the-land tools); supply chain (third parties, MSPs, logistics, SaaS); external media (malicious USB); human-based (impersonation, contractor, visitor, biometric, watering hole); IoT (cameras, sensors, printers); OT; physical (lock/key, vestibule, access passes); signal-based (Bluetooth, RF, NFC).
- **2.4 Explain types of vulnerabilities and attack surfaces.** Unsupported products; unpatched/obsolete/unmanaged systems; ports and services; applications (race conditions TOC/TOU, malicious update); code (hardcoded secrets, unsafe exception handling); OS-based; virtualization; zero-day; cryptographic vulnerabilities; unmanaged/stale credentials; rogue devices; shadow IT; wireless/low-powered communications; LLMs; identity providers; mobile devices; misconfiguration; public repositories; public object storage.
- **2.5 Given a scenario, analyze indicators of malicious activity.** Malware (ransomware, Trojan, worm, spyware, adware, virus, rootkit, keylogger, logic bomb, fileless); physical (tailgating, shoulder surfing, skimming, forced entry); network (DDoS, protocol downgrade, rogue, sniffing, spoofing, on-path, DNS attacks, cache poisoning); social engineering (smishing, vishing, phishing, whaling, spear phishing, quishing, impersonation, deepfake); IoCs (hash, IP, domain, malicious processes, file system artifacts, timestamp, log manipulation, excessive resource consumption, plaintext strings, account lockout, impossible travel, concurrent sessions); application attacks (injection, buffer overflow, replay, privilege escalation, forgery, directory traversal); credential attacks (password spraying, brute force, user enumeration, replay, MFA bypass).
- **2.6 Summarize threats and vulnerabilities associated with AI usage.** Model manipulation, poisoning, prompt injection, data loss, bias, explainability, hallucinations, jailbreaking, evasion, privacy, ethical considerations, session hijacking, code execution.

### 3.0 Security Architecture
- **3.1 Compare and contrast security implications of different architecture models.** Cloud (serverless, multicloud, hybrid/private/public/community), IaC, OT, on-premises, air-gapped, microservices, logical/physical segmentation; technical considerations (availability, resilience, proprietary vs open source, usability, responsibility, compute, power, ease of recovery); business considerations (data sovereignty, classification, cost, ownership, environmental, scalability, risk).
- **3.2 Given a scenario, manage the security architecture to best protect the infrastructure.** Device placement, security zones, attack surface, diversity; Zero Trust architecture (user auth, device health/inventory, app access control); secure communication/access (VPN, remote access, tunneling, user management/least privilege, E2E encrypted messaging, out-of-band management, file transfer, SSE); identity management (gMSAs, least-privilege accounts, privilege creep); failure modes (fail-open/fail-closed).
- **3.3 Summarize concepts and strategies used to protect data.** Structured/unstructured; at rest/in use/in transit; classifications (sensitive, secret, critical, confidential, public, top secret, restricted); methods (masking, hashing, filtering, tokenization, encryption, data transpose, deidentification, obfuscation); roles (owner, custodian, steward, operator, controller, subprocessor); handling (endpoints, marking/labeling, geofencing, location, placement); life cycle (creation, management, distribution, retention, disposal); compliance (standards, health, personal, financial, child/minor, IP, legal).
- **3.4 Explain the importance of resilience and recovery in security architecture.** Site considerations (hot/warm/cold, environmental); platform diversity (vendor, hardware, virtualization); redundancy (load balancing, clustering, autoscaling, HA, multicloud, power: UPS/RPS/generator/surge); storage; backups (retention, immutability, scope, restoration testing); testing (failover, simulation, parallel processing); DR; BC; capacity planning; metrics RTO, RPO, MTTR, MTBF.

### 4.0 Security Operations
- **4.1 Given a scenario, apply mitigating controls, techniques, and solutions to secure the environment.** Segmentation; access controls; hardening; sandboxing; deception/disruption (honeypot, honeynet, honeyfile, honeytoken, canary account); monitoring/alerting; MDM; application control (allow/block lists); IDS/IPS (NIDS/NIPS, HIDS/HIPS, WIPS); firewalls (rate limiting, WAF, rule-based, UTM, L4/L7); content filter (DLP, agent-based, centralized proxy); endpoint security (EDR, XDR, antivirus); NAC (captive portal, 802.1X, posture/compliance); repositories/secrets scanning; application security (input validation, secure cookies, static analysis, code signing); email security (DMARC, SPF, DKIM, BIMI); OS security (Group Policy, SELinux).
- **4.2 Explain security implications of proper hardware, software, and data asset management.** Asset management life cycle; planning/scoping; acquisition/procurement; assignment/accounting; monitoring/asset tracking; disposal/decommissioning.
- **4.3 Given a scenario, perform tasks associated with vulnerability management.** Identification (scanning, IPAM, CSPM, source code review); prioritization (severity, pentest report review); remediation; verification; reporting (internal, external, bounty, responsible disclosure).
- **4.4 Explain security alerting and monitoring concepts and tools.** Monitoring systems/apps/infrastructure; log aggregation, alerting, scanning, archiving, reporting, alert tuning; tools (benchmarks, agents/agentless, SIEM, antivirus, DLP, vulnerability scanners, orchestration, packet analyzer); protocols (NetFlow, SNMP, syslog, SCAP); automated alerts; port mirroring; dashboards; network management systems.
- **4.5 Given a scenario, apply concepts related to identity and access management.** Provisioning/deprovisioning; permissions; identity proofing; federation; SSO (SAML, LDAP, OAuth); account types (user, privileged global/local, service, third-party, emergency access); MFA (hard/soft token, biometrics, OTP, backup code); access control models (rule, role, time-based, mandatory, discretionary, just-in-time); access management (auth, logical/technical and administrative/business policies); access review; password concepts (passkey, manager, passwordless, best practices, compromised credential monitoring, account auditing, policy report).
- **4.6 Given a scenario, apply automation and orchestration solutions to secure operations.** Use cases (user/resource provisioning, desired state management, anomaly detection, ticket management); considerations (guardrails, automation logic, process engineering, complexity, financial, process risks, deployment); AI capabilities (agentic, chatbot, predictive analysis, AI-augmented baselines); intended outcomes (efficiency, enforcing baselines, continuous improvement, productivity, reduced downtime, proactivity); SecOps CI/CD; workflows (automation, integrations).
- **4.7 Summarize concepts associated with incident response activities.** Preparation (training, testing, tabletop, playbooks, simulation, roles); identification (detection, internal/external advisory, threat hunting); investigation (forensics, chain of custody, e-discovery, preservation); containment (quarantine/isolation); negotiation; eradication/recovery; notification/external reporting (stakeholders, customers, law enforcement, mandatory); post-incident (lessons learned, RCA, PIR).
- **4.8 Given a scenario, use data, artifacts and sources to support a security investigation.** Log/trace types (access/accounting logical/physical, device, server, app, auth, communication, audit, endpoint, network, metadata); sources (vuln scans, automated reports, NetFlow/IPFIX, surveillance footage, security tools, dashboards, packet captures); file/log integrity; system image (memory dump, bit-level copy, snapshot); stakeholders (HR, accounts, legal); log-parsing techniques.

### 5.0 Security Program Management and Oversight
- **5.1 Explain the importance of governance, risk, and compliance artifacts.** Guidelines (benchmarks, advisories, implementation guides, reference architecture); standards (baselines, passwords, physical, RFC, encryption); procedures (SOP, runbooks); plans (BC, DR); policies (BYOD, AUP, clean desk, infosec, IR, data classification/retention, access control, data disposal, vuln disclosure, privacy).
- **5.2 Explain the impact of risk management processes on security.** Risk identification (asset ID, ownership); assessment (scoring, categorization); analysis (impact, likelihood, owner, current mitigations, qualitative vs quantitative); risk register (communication, reviews); treatment (transfer, accept, avoid, mitigate); business considerations (BIA, risk appetite, residual risk, stakeholder involvement, management oversight, regulatory, legal, SLE, ALE, ARO).
- **5.3 Explain the assessment and management processes associated with third-party risk.** Vendor selection (RFP, RFI, RFQ, EOI, due diligence, conflict of interest); agreement types (SLA, SLO, MOU, MOA, NDA, MSA, SOW); vendor monitoring (right to audit, service-level monitoring, vendor registry, assessment, compliance attestation, pentest); limitations/constraints (staffing, resource, environment, legal/regulatory, geography/jurisdiction, financial/ROI, vendor lock-in, assurance mechanisms); rules of engagement.
- **5.4 Summarize elements of effective security compliance.** Compliance training (data handling, AML/CTF, anti-bribery); monitoring (attestations, acknowledgements); consequences (reputation, financial, legal, contractual, sanctions, loss of license); privacy (right to be forgotten, opt-in/out, correction, processing restrictions/prevention, controller vs processor, ownership); legal compliance (legal hold, legal orders, data retention).
- **5.5 Explain concepts associated with audit and assessment activities.** Data gathering (sampling, questionnaires, interviews, assertion, references: MITRE ATT&CK, Cyber Kill Chain, Diamond Model); scoping (audit charter, frequency); engagement types (gap analysis, internal compliance/committee/self-assessment, external exams/assessments/regulatory/independent third-party, benchmarking); pentesting (known/unknown/partially known, physical, offensive, defensive, integrated, passive/active recon); frameworks/standards; functional testing; behavioral testing.
- **5.6 Given a scenario, apply security awareness concepts.** Training types (initial/onboarding, ongoing, targeted, corrective); delivery (LMS, self-service, 1:1, 1:many); reporting/monitoring effectiveness (metrics, managerial reports, personnel behavior risk scoring); topics (social engineering, emerging topics, passwords/credentials, remote/hybrid, BYOD, BEC, removable media/cables, situational awareness, opsec).

## Quality bar / common failure modes to avoid
1. **Two defensible answers.** Make three options clearly inferior in the scenario. State constraints (e.g., "no downtime allowed", "the account is already compromised") that rule out attractive distractors.
2. **Definition recall in disguise.** Every stem must place the concept in a work situation. "A security analyst is reviewing..." is a start, but the scenario must give concrete evidence to analyze.
3. **Letter references in explanations.** Never use "A is wrong"; explain the substance.
4. **Outdated facts.** SY0-801 includes AI risks, SSE, passkeys, modern cloud/IaC. Do not treat MFA as foolproof or discourage long passphrases based on old complexity rules.
5. **Trivia over objectives.** No obscure product commands or beyond-scope standards. No real exam dumps.
6. **Near-duplicate stems.** If two questions use nearly the same setup and answer, replace one with a different sub-topic/industry.
7. **Implausible distractors.** Each wrong answer should correspond to a real misconception, not a nonsense action.

## Self-check before finishing
Run Python to verify:
- top-level `cluster` matches file name;
- `questions` count matches assignment;
- exact set/objective counts per assignment;
- every stem 35-95 words, options 4 unique strings, answer integer 0-3;
- difficulty counts roughly 25/50/25;
- no duplicate option text, no duplicate stem openings;
- `json.load` succeeds.
Do not write any markdown fences in the JSON file.
