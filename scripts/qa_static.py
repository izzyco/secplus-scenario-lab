#!/usr/bin/env python3
"""Static QA gate for the built app: checks the HTML/JS/data without a browser.

Usage: python3 scripts/qa_static.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html_path = ROOT / "index.html"
errors: list[str] = []
notes: list[str] = []

if not html_path.exists():
    print("index.html missing — run scripts/build_app.py first")
    sys.exit(1)

html = html_path.read_text()
bank = json.loads((ROOT / "data" / "bank.json").read_text())

# 1. payload extraction
m = re.search(r"const DATA = (\{.*?\});\n", html, re.S)
if not m:
    errors.append("DATA payload not found in HTML")
    print("STATIC QA FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
try:
    data = json.loads(m.group(1))
except Exception as exc:
    errors.append(f"DATA payload not valid JSON: {exc}")
    data = None

if data:
    if len(data["questions"]) != 200:
        errors.append(f"app carries {len(data['questions'])} questions, expected 200")
    for q in data["questions"]:
        if len(q["a"]) != 4:
            errors.append(f"{q['id']}: not 4 options")
        if not (0 <= q["k"] <= 3):
            errors.append(f"{q['id']}: bad key")
    sets = {}
    for q in data["questions"]:
        sets[q["set"]] = sets.get(q["set"], 0) + 1
    if sets != {"A": 50, "B": 50, "C": 50, "D": 50}:
        errors.append(f"set sizes wrong: {sets}")
    else:
        notes.append(f"set sizes {sets}")
    # every question referenced in bank.json must be in the app
    bank_ids = {q["qid"] for q in bank["questions"]}
    app_ids = {q["id"] for q in data["questions"]}
    if bank_ids != app_ids:
        errors.append(f"app/bank id mismatch: {len(bank_ids - app_ids)} missing, {len(app_ids - bank_ids)} extra")

# 2. script body syntax check via node
script = re.search(r"<script>(.*)</script>", html, re.S)
if not script:
    errors.append("no <script> block")
else:
    body = script.group(1)
    tmp = ROOT / "scripts" / ".qa_app.js"
    tmp.write_text(body)
    import subprocess
    r = subprocess.run(["node", "--check", str(tmp)], capture_output=True, text=True)
    if r.returncode != 0:
        errors.append("node --check failed: " + r.stderr.strip()[:600])
    else:
        notes.append("node --check: script parses")
    tmp.unlink(missing_ok=True)

# 3. required UI affordances
for needle, label in [
    ('id="screenHome"', "home screen"),
    ('id="screenQuiz"', "quiz screen"),
    ('id="screenSummary"', "summary screen"),
    ('id="setGrid"', "set picker"),
    ('id="selLen"', "length select"),
    ('id="selDom"', "domain select"),
    ('id="rngDiff"', "difficulty slider"),
    ('id="chkMissed"', "missed-only toggle"),
    ('id="btnStart"', "start button"),
    ('id="btnReset"', "reset button"),
    ('role="status"', "live region"),
    ('aria-live="polite"', "aria-live"),
    ('@media print', "print rules"),
    ('scroll-behavior:auto', "no smooth scroll"),
    ('focus-visible', "focus ring"),
    ('prefers-reduced-motion', "reduced motion"),
    ('viewport', "viewport meta"),
    ('Not official exam material', "AI provenance disclaimer"),
]:
    if needle not in html:
        errors.append(f"missing {label} ({needle})")

# 4. no native dialogs other than the destructive reset confirm
alerts = len(re.findall(r"\balert\s*\(", html))
confirms = len(re.findall(r"\bconfirm\s*\(", html))
if alerts:
    errors.append(f"{alerts} native alert() call(s) — use an inline toast")
if confirms > 1:
    errors.append(f"{confirms} confirm() calls — only the destructive reset may use one")
notes.append(f"dialogs: alert={alerts} confirm={confirms}")

# 5. required a11y / responsive CSS
for needle, label in [
    ("min-height:44px", "44px tap targets"),
    ("min-height:48px", "48px primary controls"),
    ("@media (max-width:420px)", "narrow breakpoint"),
    ("scrollbar-color", "themed scrollbar"),
]:
    if needle not in html:
        errors.append(f"missing {label}")

# 6. no external JS / no third-party scripts
for pat, label in [(r"<script[^>]+src=", "external script"), (r"cdn\.", "cdn reference")]:
    if re.search(pat, html, re.I):
        errors.append(f"external dependency: {label}")

# 7. title/description
title = re.search(r"<title>(.*?)</title>", html, re.S)
if not title or "SY0-801" not in title.group(1):
    errors.append("title missing exam code")

print("STATIC QA", "FAIL" if errors else "PASS")
for n in notes:
    print("  ·", n)
for e in errors:
    print(" -", e)
print(f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
