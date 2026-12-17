# SEC+ Scenario Lab

Scenario-based practice for CompTIA Security+ **SY0-801 (V8)** — 200 original questions in four sets of 50, mapped to the official exam objectives and domain weights.

**Live site:** https://izzyco.github.io/secplus-scenario-lab/

## What's in it

- **4 sets × 50 questions** (A/B/C/D), every question a workplace scenario, not a definition recall
- Coverage matched to the five SY0-801 domains: General Security Concepts 16%, Threats/Vulnerabilities/Attacks 24%, Security Architecture 19%, Security Operations 27%, Security Program Management & Oversight 14%
- Objective-level tagging on every item (1.1–5.6), including the new **2.6 AI threats** objective
- Instant feedback with a full explanation plus a one-line takeaway for each answer
- Session builder: length (10/25/50), domain filter, difficulty slider, missed-only drill, shuffle
- Per-domain score breakdown on the summary screen, with a drill of everything you missed or skipped
- A 14-day study plan on the landing page
- Progress stored in `localStorage` on your own device, keyed by question content — no account, no server, no tracking

## Repo layout

```
index.html            the app (single file, self-contained, no build step to serve it)
data/bank.json        the 200-question bank, merged + answer-key balanced
data/clusters/        the 10 authoring clusters (source of truth for the bank)
data/objectives.json  official SY0-801 domain/objective map
scripts/build_bank.py validate clusters → merge → rebalance answer keys → bank.json
scripts/build_app.py  bank.json → index.html
scripts/qa_static.py  static gate on the built app (a11y, dialogs, parse check)
scripts/review_round.py adversarial content review of a cluster
AUTHORING_BRIEF.md    the brief the question authors worked from
```

## Rebuild

```bash
python3 scripts/build_bank.py     # validate + merge + rebalance
python3 scripts/build_app.py      # regenerate index.html
python3 scripts/qa_static.py      # static QA gate
```

## Disclaimer

Practice content generated with AI and checked against the official CompTIA SY0-801 exam objectives document (v2.0). **Not official exam material.** Not affiliated with, endorsed by, or sponsored by CompTIA, Inc. CompTIA, Security+ and SY0-801 are trademarks of CompTIA, Inc., used here only to identify the exam. Verify against primary sources before relying on any of it. All scenarios are synthetic — no real people, systems, or organizations.
