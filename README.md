# SEC+ Scenario Lab

Scenario-based practice for CompTIA Security+ **SY0-701 (V7)** — 200 original questions in four sets of 50, mapped to the official exam objectives and domain weights.

**Live site:** https://izzyco.github.io/secplus-scenario-lab/

## What's in it

- **4 sets × 50 questions** (A/B/C/D), every question a workplace scenario, not a definition recall
- Coverage matched to the five SY0-701 domains: General Security Concepts 12%, Threats/Vulnerabilities/Mitigations 22%, Security Architecture 18%, Security Operations 28%, Security Program Management & Oversight 20%
- Objective-level tagging on every item (28 objectives, 1.1–5.6)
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
data/objectives.json  official SY0-701 domain/objective map
data/new_701.json     the 35 SY0-701 gap questions added in the refactor
scripts/build_bank.py validate clusters → merge → rebalance answer keys → bank.json
scripts/build_app.py  bank.json → index.html
scripts/qa_static.py  static gate on the built app (a11y, dialogs, parse check)
scripts/refactor_701.py  one-off 801 → 701 bank refactor (kept for provenance)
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

Practice content generated with AI and checked against the official CompTIA SY0-701 exam objectives document (v6.0, 2023). **Not official exam material.** Not affiliated with, endorsed by, or sponsored by CompTIA, Inc. CompTIA, Security+ and SY0-701 are trademarks of CompTIA, Inc., used here only to identify the exam. Verify against primary sources before relying on any of it. All scenarios are synthetic — no real people, systems, or organizations.
