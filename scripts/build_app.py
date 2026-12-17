#!/usr/bin/env python3
"""Build the single-file SEC+ Scenario Lab app from data/bank.json.

Usage: python3 scripts/build_app.py
Output: index.html (self-contained, no external JS)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
bank = json.loads((DATA / "bank.json").read_text())
objectives = json.loads((DATA / "objectives.json").read_text())

DOMAIN_ORDER = [d["id"] for d in objectives["domains"]]
DOMAIN_META = {
    d["id"]: {"name": d["name"], "short": d["short"], "weight": d["weight"]}
    for d in objectives["domains"]
}
OBJ_TEXT = {
    obj: text
    for d in objectives["domains"]
    for obj, text in d["objectives"].items()
}

QUESTIONS = []
for q in bank["questions"]:
    QUESTIONS.append({
        "id": q["qid"],
        "set": q["set"],
        "d": q["domain"],
        "o": q["objective"],
        "diff": q["difficulty"],
        "q": q["stem"],
        "a": q["options"],
        "k": q["answer"],
        "e": q["explanation"],
        "t": q["takeaway"],
    })

PAYLOAD = json.dumps({
    "exam": bank["exam"],
    "version": bank["version"],
    "built": bank["built_at"],
    "domains": DOMAIN_META,
    "objText": OBJ_TEXT,
    "domainOrder": DOMAIN_ORDER,
    "questions": QUESTIONS,
}, ensure_ascii=False, separators=(",", ":"))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SEC+ Scenario Lab — CompTIA Security+ SY0-701 Practice</title>
<meta name="description" content="200 scenario-based practice questions for CompTIA Security+ SY0-701 (V7), in four 50-question sets, with instant explanations.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#12161F; --surface:#1B2130; --surface-2:#212836; --border:#2C3446;
  --ink:#E8EAF0; --ink-soft:#A5ADBD; --ink-faint:#7D8699;
  --sage:#4FB39A; --sage-text:#8ED3BF;
  --peach:#E58BB0; --peach-text:#F2B8CF;
  --gold:#E0A15E; --gold-text:#F0C595;
  --good-bg:rgba(79,179,154,.14); --bad-bg:rgba(229,139,176,.14);
  --radius:14px;
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:auto;-webkit-text-size-adjust:100%}
body{
  background:var(--bg); color:var(--ink);
  font-family:"Hanken Grotesk",system-ui,-apple-system,Segoe UI,sans-serif;
  font-size:16px; line-height:1.55; padding-bottom:104px;
  scrollbar-color:#2C3446 #12161F;
}
body::-webkit-scrollbar{width:11px;height:11px}
body::-webkit-scrollbar-track{background:#12161F}
body::-webkit-scrollbar-thumb{background:#2C3446;border-radius:6px}
body::-webkit-scrollbar-thumb:hover{background:#3A445C}
.mono{font-family:"Geist Mono",ui-monospace,SFMono-Regular,Menlo,monospace}
.wrap{max-width:720px;margin:0 auto;padding:0 16px}
a{color:var(--sage-text)}
:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.hidden{display:none !important}

/* ---------- header ---------- */
header.top{
  position:sticky;top:0;z-index:40;
  background:rgba(18,22,31,.94);backdrop-filter:blur(8px);
  border-bottom:1px solid var(--border);
}
.top .wrap{display:flex;align-items:center;gap:12px;min-height:60px;padding-top:8px;padding-bottom:8px}
.brand{display:flex;flex-direction:column;min-width:0;flex:1 1 auto}
.brand b{font-size:17px;letter-spacing:.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brand span{font-size:11px;color:var(--ink-faint);letter-spacing:.06em;text-transform:uppercase}
.pill{
  font-family:"Geist Mono",monospace;font-size:12px;color:var(--gold-text);
  background:rgba(224,161,94,.12);border:1px solid rgba(224,161,94,.32);
  border-radius:999px;padding:6px 11px;white-space:nowrap
}
.pill.good{color:var(--sage-text);background:var(--good-bg);border-color:rgba(79,179,154,.35)}
.pill.bad{color:var(--peach-text);background:var(--bad-bg);border-color:rgba(229,139,176,.35)}

/* ---------- sections ---------- */
section.block{padding:26px 0 6px}
h2.sec{
  font-size:13px;font-family:"Geist Mono",monospace;letter-spacing:.14em;text-transform:uppercase;
  color:var(--ink-faint);margin-bottom:14px;display:flex;align-items:center;gap:10px
}
h2.sec::after{content:"";flex:1 1 auto;height:1px;background:var(--border)}
h1.hero{font-size:27px;line-height:1.2;letter-spacing:-.4px;margin-bottom:8px}
.lede{color:var(--ink-soft);font-size:15px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px}
.stack{display:flex;flex-direction:column;gap:12px}

/* ---------- home ---------- */
.setgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(158px,1fr));gap:10px}
.setcard{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);
  padding:14px;display:flex;flex-direction:column;gap:6px;text-align:left;
  color:var(--ink);cursor:pointer;font-family:inherit;min-height:44px
}
.setcard:hover{border-color:#3C4860;background:var(--surface-2)}
.setcard[aria-pressed="true"]{border-color:var(--sage);box-shadow:0 0 0 1px var(--sage) inset}
.setcard .lbl{font-family:"Geist Mono",monospace;font-size:11px;letter-spacing:.12em;color:var(--gold-text)}
.setcard .nm{font-size:16px;font-weight:600}
.setcard .meta{font-size:12px;color:var(--ink-faint);font-family:"Geist Mono",monospace}
.bar{height:5px;border-radius:3px;background:#28303F;overflow:hidden;margin-top:2px}
.bar i{display:block;height:100%;background:var(--sage)}

.ctrl{display:flex;flex-direction:column;gap:7px}
.ctrl label{font-size:12px;font-family:"Geist Mono",monospace;letter-spacing:.08em;color:var(--ink-faint);text-transform:uppercase}
select,input[type=range]{width:100%;min-width:0}
select{
  background:var(--surface-2);color:var(--ink);border:1px solid var(--border);
  border-radius:9px;padding:11px 12px;font-family:inherit;font-size:15px;min-height:44px
}
input[type=range]{accent-color:var(--gold);height:34px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.check{display:flex;align-items:center;gap:10px;min-height:44px;font-size:14px;color:var(--ink-soft);cursor:pointer}
.check input{width:19px;height:19px;accent-color:var(--sage);flex:0 0 auto}
.btn{
  background:var(--sage);color:#0B1512;border:none;border-radius:10px;padding:14px 18px;
  font-family:inherit;font-size:15px;font-weight:600;cursor:pointer;min-height:48px;width:100%
}
.btn:hover{filter:brightness(1.08)}
.btn:disabled{opacity:.42;cursor:not-allowed;filter:none}
.btn.ghost{background:transparent;color:var(--ink-soft);border:1px solid var(--border);font-weight:500}
.btn.ghost:hover{border-color:var(--ink-faint);color:var(--ink)}
.btnrow{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.note{font-size:13px;color:var(--ink-faint);line-height:1.5}
.sliderval{font-family:"Geist Mono",monospace;font-size:13px;color:var(--gold-text)}

/* ---------- plan ---------- */
.plan ol{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:10px}
.plan li{color:var(--ink-soft);font-size:14.5px}
.plan li b{color:var(--ink)}
.kbd{
  font-family:"Geist Mono",monospace;font-size:11.5px;color:var(--gold-text);
  background:rgba(224,161,94,.10);border:1px solid rgba(224,161,94,.28);
  border-radius:5px;padding:1px 6px
}
.wtable{width:100%;border-collapse:collapse;font-size:13.5px}
.wtable th,.wtable td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--border);vertical-align:top}
.wtable th{color:var(--sage-text);font-weight:600;font-size:12px;letter-spacing:.05em;text-transform:uppercase;font-family:"Geist Mono",monospace}
.wtable td.num{font-family:"Geist Mono",monospace;color:var(--gold-text);white-space:nowrap}
.wtable tr:last-child td{border-bottom:none}

/* ---------- quiz ---------- */
.qmeta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}
.tag{
  font-family:"Geist Mono",monospace;font-size:11px;letter-spacing:.06em;
  color:var(--ink-faint);border:1px solid var(--border);border-radius:6px;padding:4px 8px
}
.tag.dom{color:var(--sage-text);border-color:rgba(79,179,154,.35)}
.tag.obj{color:var(--gold-text);border-color:rgba(224,161,94,.3)}
.qtext{font-size:16.5px;line-height:1.62;color:var(--ink)}
.opts{display:flex;flex-direction:column;gap:10px;margin-top:16px}
.opt{
  display:flex;gap:12px;align-items:flex-start;text-align:left;width:100%;
  background:var(--surface);border:1px solid var(--border);border-radius:11px;
  padding:13px 14px;color:var(--ink);font-family:inherit;font-size:15px;line-height:1.5;
  cursor:pointer;min-height:48px
}
.opt:hover:not(:disabled){border-color:#3C4860;background:var(--surface-2)}
.opt:disabled{cursor:default}
.opt .k{
  flex:0 0 auto;width:25px;height:25px;border-radius:6px;border:1px solid var(--border);
  display:flex;align-items:center;justify-content:center;
  font-family:"Geist Mono",monospace;font-size:12px;color:var(--ink-faint);margin-top:1px
}
.opt.correct{border-color:var(--sage);background:var(--good-bg)}
.opt.correct .k{border-color:var(--sage);color:var(--sage-text)}
.opt.wrong{border-color:var(--peach);background:var(--bad-bg)}
.opt.wrong .k{border-color:var(--peach);color:var(--peach-text)}
.opt.muted{opacity:.62}
.verdict{
  margin-top:16px;padding:14px 16px;border-radius:11px;border:1px solid var(--border);
  border-left:3px solid var(--gold);background:var(--surface-2)
}
.verdict .vt{
  font-family:"Geist Mono",monospace;font-size:12px;letter-spacing:.12em;text-transform:uppercase;
  margin-bottom:7px
}
.verdict .vt.ok{color:var(--sage-text)}
.verdict .vt.no{color:var(--peach-text)}
.verdict p{font-size:14.5px;color:var(--ink-soft);line-height:1.6}
.verdict .take{margin-top:11px;padding-top:11px;border-top:1px solid var(--border);font-size:14px;color:var(--ink)}
.verdict .take b{color:var(--gold-text);font-family:"Geist Mono",monospace;font-size:11px;letter-spacing:.1em;display:block;margin-bottom:4px;text-transform:uppercase}

/* ---------- progress rail ---------- */
.rail{display:flex;gap:3px;height:6px;margin:14px 0 4px}
.rail i{flex:1 1 0;background:#28303F;border-radius:2px}
.rail i.ok{background:var(--sage)}
.rail i.no{background:var(--peach)}
.rail i.cur{background:var(--gold)}

/* ---------- footer nav ---------- */
nav.bottom{
  position:fixed;left:0;right:0;bottom:0;z-index:50;
  background:rgba(18,22,31,.96);backdrop-filter:blur(8px);border-top:1px solid var(--border);
  padding:10px 0 max(10px,env(safe-area-inset-bottom))
}
nav.bottom .wrap{display:flex;align-items:center;gap:10px}
nav.bottom .btn{width:auto;flex:1 1 0}
.counter{
  font-family:"Geist Mono",monospace;font-size:13px;color:var(--ink-soft);
  min-width:74px;text-align:center;flex:0 0 auto
}

/* ---------- summary ---------- */
.scorebig{font-family:"Geist Mono",monospace;font-size:44px;color:var(--gold-text);line-height:1}
.dgrid{display:grid;grid-template-columns:1fr;gap:9px}
.drow{background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:12px 14px}
.drow .top{display:flex;justify-content:space-between;gap:10px;font-size:14px}
.drow .nm{font-weight:600}
.drow .sc{font-family:"Geist Mono",monospace;color:var(--gold-text);font-size:13px;white-space:nowrap}
.drow .sub{font-size:12px;color:var(--ink-faint);font-family:"Geist Mono",monospace;margin-top:6px}
.mini{height:5px;border-radius:3px;background:#28303F;overflow:hidden;margin-top:8px}
.mini i{display:block;height:100%;background:var(--sage)}
.misslist{display:flex;flex-direction:column;gap:8px}
.miss{
  background:var(--surface);border:1px solid var(--border);border-left:3px solid var(--peach);
  border-radius:10px;padding:11px 13px;font-size:14px;color:var(--ink-soft)
}
.miss b{display:block;color:var(--ink);font-size:13px;font-family:"Geist Mono",monospace;margin-bottom:5px;color:var(--peach-text)}
.clean{
  background:var(--good-bg);border:1px solid rgba(79,179,154,.35);border-left:3px solid var(--sage);
  border-radius:10px;padding:11px 13px;font-size:14px;color:var(--sage-text)
}

/* ---------- misc ---------- */
.disclaimer{
  margin-top:8px;font-size:12.5px;color:var(--ink-faint);line-height:1.55;
  border-top:1px solid var(--border);padding-top:14px
}
footer.page{border-top:1px solid var(--border);margin-top:34px;padding:22px 0 30px}
.toast{
  position:fixed;left:50%;bottom:96px;transform:translateX(-50%);z-index:60;
  background:var(--surface-2);border:1px solid var(--border);border-radius:10px;
  padding:11px 16px;font-size:13.5px;color:var(--ink-soft);max-width:min(92vw,520px);
  text-align:center
}
@media (prefers-reduced-motion:reduce){*{transition:none !important;animation:none !important}}
@media (max-width:420px){
  .row2{grid-template-columns:1fr}
  .btnrow{grid-template-columns:1fr}
  h1.hero{font-size:23px}
  body{font-size:15.5px}
}
@media print{
  :root{--bg:#fff;--surface:#fff;--surface-2:#fafafa;--border:#bbb;--ink:#111;--ink-soft:#333;--ink-faint:#555;--sage:#12654f;--sage-text:#12654f;--peach:#a32c60;--peach-text:#a32c60;--gold:#8a5a12;--gold-text:#8a5a12;--good-bg:#eef8f4;--bad-bg:#fdeef3}
  body{background:#fff;color:#111;padding-bottom:0}
  header.top,nav.bottom,.btn,.setcard:hover{position:static;background:#fff;border-color:#bbb}
  nav.bottom{display:none}
  .card,.setcard,.miss,.drow{border-color:#bbb;break-inside:avoid}
  .opt.correct{border-color:#12654f;background:#eef8f4}
  .opt.wrong{border-color:#a32c60;background:#fdeef3}
  a{color:#111}
}
</style>
</head>
<body>

<header class="top">
  <div class="wrap">
    <div class="brand">
      <b>SEC+ Scenario Lab</b>
      <span class="mono">SY0-701 · V7 · 200 scenarios</span>
    </div>
    <div class="pill mono" id="pillTop">Set A</div>
  </div>
</header>

<main>
<noscript>
  <div class="wrap" style="padding-top:24px">
    <div class="card">
      <b>This practice app needs JavaScript.</b>
      <p class="note" style="margin-top:8px">Enable JavaScript for this page to load the question bank and run the quiz. Nothing is sent anywhere — the questions are embedded in this file and your answers stay in this browser.</p>
    </div>
  </div>
</noscript>
<!-- ============ HOME ============ -->
<div id="screenHome">
  <section class="block wrap">
    <h1 class="hero">Pass Security+ by answering scenarios, not definitions.</h1>
    <p class="lede">Four sets of 50 scenario questions mapped to the SY0-701 (V7) objectives and domain weights. Tap an answer, get the reasoning immediately, and drill what you miss.</p>
  </section>

  <section class="block wrap">
    <h2 class="sec">Pick a set</h2>
    <div class="setgrid" id="setGrid" role="group" aria-label="Question set"></div>
  </section>

  <section class="block wrap">
    <h2 class="sec">Session builder</h2>
    <div class="card stack">
      <div class="row2">
        <div class="ctrl">
          <label for="selLen">Length</label>
          <select id="selLen">
            <option value="10">10 questions</option>
            <option value="25">25 questions</option>
            <option value="50" selected>50 questions (full set)</option>
          </select>
        </div>
        <div class="ctrl">
          <label for="selDom">Domain</label>
          <select id="selDom"><option value="all">All domains</option></select>
        </div>
      </div>
      <div class="ctrl">
        <label for="rngDiff">Difficulty mix <span class="sliderval" id="diffVal">balanced</span></label>
        <input type="range" id="rngDiff" min="0" max="100" value="50" step="25">
        <span class="note" id="mixPreview"></span>
      </div>
      <label class="check"><input type="checkbox" id="chkMissed"> Only questions I got wrong before</label>
      <label class="check"><input type="checkbox" id="chkShuffle" checked> Shuffle question order</label>
      <button class="btn" id="btnStart">Start session</button>
      <div class="btnrow">
        <button class="btn ghost" id="btnResume">Resume last session</button>
        <button class="btn ghost" id="btnReset">Reset all progress</button>
      </div>
      <p class="note">Progress is stored on this device only, keyed by question content, so rebuilding the app never remaps your answers. No account, no server.</p>
    </div>
  </section>

  <section class="block wrap">
    <h2 class="sec">Study plan</h2>
    <div class="card plan">
      <ol>
        <li><b>Day 1 — map the exam.</b> Read the domain weights below, then skim the 28 objectives. Know that Operations (28%) and Threats (22%) together are 50% of the exam.</li>
        <li><b>Days 2–5 — one set per day, untimed.</b> Do Set A on day 2. The instant explanations are the study material; read every one, including the ones you got right.</li>
        <li><b>Days 6–9 — timed sets.</b> 50 questions in 55 minutes. The real exam allows 90 minutes for up to 90 questions, so 55 minutes for 50 is deliberately faster.</li>
        <li><b>Days 10–13 — drill misses only.</b> Tick "Only questions I got wrong before." No new content. Re-read the takeaway line for each miss.</li>
        <li><b>Day 14 — full mock + review.</b> One 50-question set timed, then review every miss until you can state the takeaway from memory.</li>
      </ol>
      <p class="note" style="margin-top:12px"><span class="kbd">Technique</span> Performance-based questions are where candidates lose points: they ask for a sequence. Read the scenario twice, write the ordered steps down first, then match them to the option list. The scenario-based questions in this app train exactly that reflex.</p>
    </div>
  </section>

  <section class="block wrap">
    <h2 class="sec">Exam blueprint</h2>
    <div class="card">
      <table class="wtable">
        <thead><tr><th>Domain</th><th>Weight</th><th>Objectives</th></tr></thead>
        <tbody id="blueprint"></tbody>
      </table>
      <p class="disclaimer">Practice content generated with AI and checked against the official CompTIA SY0-701 exam objectives document (v6.0, 2023). Not official exam material, not affiliated with or endorsed by CompTIA, Inc. CompTIA, Security+ and SY0-701 are trademarks of CompTIA, Inc., used here only to identify the exam. Verify against primary sources. All scenarios are synthetic — no real people, systems, or organizations.</p>
    </div>
  </section>

  <footer class="page wrap">
    <p class="note">Built for candidates who want reps, not lectures. Everything runs offline in this page — no network calls after load.</p>
  </footer>
</div>

<!-- ============ QUIZ ============ -->
<div id="screenQuiz" class="hidden">
  <section class="block wrap">
    <div class="qmeta">
      <span class="tag dom" id="qDom"></span>
      <span class="tag obj" id="qObj"></span>
      <span class="tag" id="qDiff"></span>
    </div>
    <div class="rail" id="rail" aria-hidden="true"></div>
    <p class="qtext" id="qText"></p>
    <div class="opts" id="opts" role="group" aria-label="Answer options"></div>
    <div class="verdict hidden" id="verdict" role="status" aria-live="polite">
      <div class="vt" id="vTitle"></div>
      <p id="vBody"></p>
      <div class="take"><b>Takeaway</b><span id="vTake"></span></div>
    </div>
  </section>
</div>

<!-- ============ SUMMARY ============ -->
<div id="screenSummary" class="hidden">
  <section class="block wrap">
    <h2 class="sec">Session result</h2>
    <div class="card stack" style="text-align:center">
      <div class="scorebig" id="sumScore">0%</div>
      <p class="note" id="sumLine"></p>
    </div>
  </section>
  <section class="block wrap">
    <h2 class="sec">By domain</h2>
    <div class="dgrid" id="sumDomains"></div>
  </section>
  <section class="block wrap">
    <h2 class="sec">Review your misses</h2>
    <div class="misslist" id="sumMisses"></div>
  </section>
  <section class="block wrap">
    <div class="stack">
      <button class="btn" id="btnDrillMissed">Drill everything I missed or skipped</button>
      <button class="btn ghost" id="btnBackHome">Back to home</button>
    </div>
  </section>
</div>
</main>

<nav class="bottom" id="navQuiz">
  <div class="wrap">
    <button class="btn ghost" id="btnPrev">Previous</button>
    <div class="counter mono" id="counter">0 / 0</div>
    <button class="btn" id="btnNext">Next</button>
  </div>
</nav>

<div class="toast hidden" id="toast" role="status" aria-live="polite"></div>

<script>
const DATA = __PAYLOAD__;

const KEY = "secplus-scenario-lab-v1";
const LETTERS = ["A","B","C","D"];
const $ = (id) => document.getElementById(id);

let state = {
  screen: "home",
  set: "A",
  order: [],       // question ids in play
  idx: 0,
  answered: false,
  session: {},     // picks made in the CURRENT session only (reset each session)
  answers: load().answers,   // { qid: {pick, correct, ts} } — persisted, keyed by content
  last: load().last,         // { set, order, idx }
  filters: { dom: "all", len: 50, diff: 50, missed: false, shuffle: true }
};

function load(){
  try { return JSON.parse(localStorage.getItem(KEY)) || {answers:{}, last:null}; }
  catch(e){ return {answers:{}, last:null}; }
}
function save(){
  try {
    localStorage.setItem(KEY, JSON.stringify({answers: state.answers, last: state.last, filters: state.filters}));
  } catch(e){}
}
function toast(msg){
  const t = $("toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.add("hidden"), 3200);
}

/* ---------- home rendering ---------- */
function setQuestions(name){
  return DATA.questions.filter(q => q.set === name);
}
function setStats(name){
  const qs = setQuestions(name);
  let right = 0, done = 0;
  qs.forEach(q => {
    const a = state.answers[q.id];
    if (a){ done++; if (a.pick === a.correct) right++; }
  });
  return { total: qs.length, done, right };
}
function renderSets(){
  const grid = $("setGrid");
  grid.innerHTML = "";
  ["A","B","C","D"].forEach(name => {
    const st = setStats(name);
    const btn = document.createElement("button");
    btn.className = "setcard";
    btn.type = "button";
    btn.setAttribute("aria-pressed", String(state.set === name));
    btn.innerHTML =
      '<span class="lbl">SET ' + name + '</span>' +
      '<span class="nm">' + st.done + ' / ' + st.total + ' answered</span>' +
      '<span class="meta">' + st.right + ' correct so far</span>' +
      '<span class="bar"><i style="width:' + (st.total ? Math.round(st.done/st.total*100) : 0) + '%"></i></span>';
    btn.addEventListener("click", () => {
      state.set = name;
      state.filters.dom = "all";
      $("selDom").value = "all";
      renderSets();
      mixPreview();
      $("pillTop").textContent = "Set " + name;
    });
    grid.appendChild(btn);
  });
}
function renderBlueprint(){
  const tb = $("blueprint");
  tb.innerHTML = "";
  DATA.domainOrder.forEach(d => {
    const meta = DATA.domains[d];
    const objCount = Object.keys(DATA.objText).filter(o => o.startsWith(d.split(".")[0] + ".")).length;
    const tr = document.createElement("tr");
    tr.innerHTML = '<td>' + meta.name + '</td><td class="num">' + meta.weight + '%</td><td class="num">' + objCount + ' objectives</td>';
    tb.appendChild(tr);
  });
}
function renderDomainSelect(){
  const sel = $("selDom");
  DATA.domainOrder.forEach(d => {
    const o = document.createElement("option");
    o.value = d;
    o.textContent = DATA.domains[d].short + " (" + DATA.domains[d].weight + "%)";
    sel.appendChild(o);
  });
}

/* ---------- session building ---------- */
function poolFor(f){
  let pool = DATA.questions.filter(q => q.set === state.set);
  if (f.dom !== "all") pool = pool.filter(q => q.d === f.dom);
  if (f.missed) pool = pool.filter(q => {
    const a = state.answers[q.id];
    return a && a.pick !== a.correct;
  });
  return pool;
}
function mixPreview(){
  const f = state.filters;
  const pool = poolFor(f);
  const el = $("mixPreview");
  if (!pool.length){
    el.textContent = "No questions match the current filters.";
    return;
  }
  const counts = {easy:0, medium:0, hard:0};
  pool.forEach(q => counts[q.diff]++);
  const parts = [];
  if (f.diff <= 25) parts.push("all easy");
  else if (f.diff >= 75) parts.push("all hard");
  else parts.push("balanced");
  el.textContent = "Set " + state.set + " · " + pool.length + " available ("
    + counts.easy + " easy, " + counts.medium + " medium, " + counts.hard + " hard) · target "
    + parts.join(",");
}
function buildOrder(){
  const f = state.filters;
  const pool = poolFor(f);
  if (!pool.length) return [];
  const want = Math.min(f.len, pool.length);
  const by = d => pool.filter(q => q.diff === d);
  let picked = [];
  const take = (arr, n) => {
    if (n <= 0) return;
    const c = arr.filter(q => !picked.includes(q)).slice(0, n);
    picked = picked.concat(c);
  };
  if (f.diff <= 25){
    take(by("easy"), want);
    take(by("medium"), want - picked.length);
    take(by("hard"), want - picked.length);
  } else if (f.diff >= 75){
    take(by("hard"), want);
    take(by("medium"), want - picked.length);
    take(by("easy"), want - picked.length);
  } else {
    const nEasy = Math.round(want * 0.25), nHard = Math.round(want * 0.25);
    take(by("medium"), want - nEasy - nHard);
    take(by("easy"), nEasy);
    take(by("hard"), nHard);
    take(by("easy"), want - picked.length);
    take(by("medium"), want - picked.length);
    take(by("hard"), want - picked.length);
  }
  let out = picked.slice();
  if (f.shuffle) out = shuffle(out);
  return out.map(q => q.id);
}
function shuffle(arr){
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--){
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
function byId(id){ return DATA.questions.find(q => q.id === id); }

/* ---------- quiz rendering ---------- */
function startSession(order, setName){
  if (!order.length){
    toast("No questions match those filters. Try a different domain or length.");
    return;
  }
  state.order = order;
  state.idx = 0;
  state.session = {};          // a new session re-opens every question
  state.set = setName || state.set;
  state.last = { set: state.set, order: order, idx: 0 };
  save();
  show("quiz");
  renderQuestion();
}
function show(which){
  state.screen = which;
  $("screenHome").classList.toggle("hidden", which !== "home");
  $("screenQuiz").classList.toggle("hidden", which !== "quiz");
  $("screenSummary").classList.toggle("hidden", which !== "summary");
  $("navQuiz").classList.toggle("hidden", which !== "quiz");
  window.scrollTo(0, 0);
}
function renderRail(){
  const rail = $("rail");
  rail.innerHTML = "";
  state.order.forEach((id, i) => {
    const bar = document.createElement("i");
    const a = state.session[id];
    if (a) bar.className = a.pick === a.correct ? "ok" : "no";
    else if (i === state.idx) bar.className = "cur";
    rail.appendChild(bar);
  });
}
function renderQuestion(){
  const id = state.order[state.idx];
  const q = byId(id);
  const prior = state.session[id];
  state.answered = !!prior;
  $("qDom").textContent = DATA.domains[q.d].short;
  $("qObj").textContent = q.o + " · " + DATA.objText[q.o];
  $("qDiff").textContent = q.diff;
  $("qText").textContent = q.q;
  $("counter").textContent = (state.idx + 1) + " / " + state.order.length;
  $("btnPrev").disabled = state.idx === 0;
  $("btnNext").textContent = state.idx === state.order.length - 1 ? "Finish" : "Next";
  $("pillTop").textContent = "Set " + q.set + " · " + (state.idx + 1) + "/" + state.order.length;
  renderRail();

  const box = $("opts");
  box.innerHTML = "";
  q.a.forEach((text, i) => {
    const b = document.createElement("button");
    b.className = "opt";
    b.type = "button";
    b.innerHTML = '<span class="k">' + LETTERS[i] + '</span><span class="text"></span>';
    b.querySelector(".text").textContent = text;
    b.addEventListener("click", () => pick(i));
    box.appendChild(b);
  });

  if (prior){
    paint(q, prior.pick, prior.correct);
  } else {
    $("verdict").classList.add("hidden");
  }
}
function paint(q, pick, correct){
  const box = $("opts");
  const btns = Array.from(box.children);
  btns.forEach((b, i) => {
    b.disabled = true;
    if (i === correct) b.classList.add("correct");
    else if (i === pick) b.classList.add("wrong");
    else b.classList.add("muted");
  });
  $("vTitle").textContent = pick === correct ? "Correct" : "Incorrect";
  $("vTitle").className = "vt " + (pick === correct ? "ok" : "no");
  $("vBody").textContent = q.e;
  $("vTake").textContent = q.t;
  $("verdict").classList.remove("hidden");
  const rect = $("verdict").getBoundingClientRect();
  if (rect.bottom > window.innerHeight - 90){
    $("verdict").scrollIntoView({block:"nearest"});
  }
}
function pick(i){
  if (state.answered) return;
  const id = state.order[state.idx];
  const q = byId(id);
  state.answered = true;
  const rec = { pick: i, correct: q.k, ts: Date.now() };
  state.session[id] = rec;
  state.answers[id] = rec;
  state.last = { set: state.set, order: state.order, idx: state.idx };
  save();
  paint(q, i, q.k);
  renderRail();
}

/* ---------- summary ---------- */
function finish(){
  const ids = state.order;
  let right = 0;
  const perDom = {};
  ids.forEach(id => {
    const q = byId(id);
    const a = state.session[id];
    const ok = a && a.pick === a.correct;
    if (ok) right++;
    if (!perDom[q.d]) perDom[q.d] = { right: 0, total: 0 };
    perDom[q.d].total++;
    if (ok) perDom[q.d].right++;
  });
  const pct = ids.length ? Math.round(right / ids.length * 100) : 0;
  const wrongIds = ids.filter(id => { const a = state.session[id]; return a && a.pick !== a.correct; });
  const skipped = ids.length - right - wrongIds.length;
  $("sumScore").textContent = pct + "%";
  $("sumLine").textContent = right + " of " + ids.length + " correct · " + wrongIds.length + " wrong"
    + (skipped ? " · " + skipped + " not answered" : "");

  const box = $("sumDomains");
  box.innerHTML = "";
  DATA.domainOrder.forEach(d => {
    const s = perDom[d];
    if (!s) return;
    const el = document.createElement("div");
    el.className = "drow";
    const p = Math.round(s.right / s.total * 100);
    el.innerHTML =
      '<div class="top"><span class="nm">' + DATA.domains[d].name + '</span><span class="sc">' + s.right + "/" + s.total + " · " + p + '%</span></div>' +
      '<div class="mini"><i style="width:' + p + '%"></i></div>';
    box.appendChild(el);
  });

  const miss = $("sumMisses");
  miss.innerHTML = "";
  const wrong = wrongIds;
  if (!wrong.length && !skipped){
    const el = document.createElement("div");
    el.className = "clean";
    el.textContent = "No misses in this session. Increase the length or switch sets for a harder run.";
    miss.appendChild(el);
  }
  wrong.forEach(id => {
    const q = byId(id);
    const el = document.createElement("div");
    el.className = "miss";
    const b = document.createElement("b");
    b.textContent = q.o + " · " + DATA.domains[q.d].short + " · answered wrong";
    const p = document.createElement("div");
    p.textContent = q.t;
    el.appendChild(b);
    el.appendChild(p);
    miss.appendChild(el);
  });
  ids.filter(id => !state.session[id]).forEach(id => {
    const q = byId(id);
    const el = document.createElement("div");
    el.className = "miss";
    el.style.borderLeftColor = "#E0A15E";
    const b = document.createElement("b");
    b.style.color = "#F0C595";
    b.textContent = q.o + " · " + DATA.domains[q.d].short + " · not answered";
    const p = document.createElement("div");
    p.textContent = q.t;
    el.appendChild(b);
    el.appendChild(p);
    miss.appendChild(el);
  });
  show("summary");
}

/* ---------- events ---------- */
$("btnStart").addEventListener("click", () => {
  const f = state.filters;
  f.len = parseInt($("selLen").value, 10);
  f.dom = $("selDom").value;
  f.diff = parseInt($("rngDiff").value, 10);
  f.missed = $("chkMissed").checked;
  f.shuffle = $("chkShuffle").checked;
  save();
  const order = buildOrder();
  startSession(order, state.set);
});
$("btnResume").addEventListener("click", () => {
  const last = state.last;
  if (!last || !last.order || !last.order.length){ toast("No saved session yet."); return; }
  state.set = last.set;
  state.order = last.order;
  state.idx = Math.min(last.idx || 0, last.order.length - 1);
  state.session = {};
  last.order.forEach(id => { if (state.answers[id]) state.session[id] = state.answers[id]; });
  show("quiz");
  renderQuestion();
});
$("btnReset").addEventListener("click", () => {
  if (!window.confirm("Erase all saved answers for every set on this device?")) return;
  state.answers = {};
  state.last = null;
  save();
  renderSets();
  toast("Progress cleared.");
});
$("btnNext").addEventListener("click", () => {
  if (state.idx >= state.order.length - 1){ finish(); return; }
  state.idx++;
  state.last = { set: state.set, order: state.order, idx: state.idx };
  save();
  renderQuestion();
  window.scrollTo(0, 0);
});
$("btnPrev").addEventListener("click", () => {
  if (state.idx <= 0) return;
  state.idx--;
  state.last = { set: state.set, order: state.order, idx: state.idx };
  save();
  renderQuestion();
  window.scrollTo(0, 0);
});
$("btnBackHome").addEventListener("click", () => { renderSets(); show("home"); });
$("btnDrillMissed").addEventListener("click", () => {
  const order = state.order.filter(id => {
    const a = state.session[id];
    return !a || a.pick !== a.correct;
  });
  startSession(order, state.set);
});
$("selLen").addEventListener("change", () => { state.filters.len = parseInt($("selLen").value, 10); save(); mixPreview(); });
$("selDom").addEventListener("change", () => { state.filters.dom = $("selDom").value; save(); mixPreview(); });
$("chkMissed").addEventListener("change", () => { state.filters.missed = $("chkMissed").checked; save(); mixPreview(); });
$("chkShuffle").addEventListener("change", () => { state.filters.shuffle = $("chkShuffle").checked; save(); });
$("rngDiff").addEventListener("input", () => {
  const v = parseInt($("rngDiff").value, 10);
  state.filters.diff = v;
  $("diffVal").textContent = v <= 25 ? "mostly easy" : v >= 75 ? "mostly hard" : "balanced";
  save();
  mixPreview();
});
document.addEventListener("keydown", (e) => {
  if (state.screen !== "quiz") return;
  if (e.target && e.target.tagName === "BUTTON") return;   // let the focused button handle Enter
  if (e.key >= "1" && e.key <= "4"){
    const i = parseInt(e.key, 10) - 1;
    if (!state.answered && i < 4){ e.preventDefault(); pick(i); }
  }
});

/* ---------- init ---------- */
(function init(){
  renderDomainSelect();
  if (state.filters){
    $("selLen").value = String(state.filters.len || 50);
    $("selDom").value = state.filters.dom || "all";
    $("rngDiff").value = String(state.filters.diff || 50);
    $("chkMissed").checked = !!state.filters.missed;
    $("chkShuffle").checked = state.filters.shuffle !== false;
    $("diffVal").textContent = (state.filters.diff || 50) <= 25 ? "mostly easy" : (state.filters.diff || 50) >= 75 ? "mostly hard" : "balanced";
  }
  renderBlueprint();
  renderSets();
  mixPreview();
})();
</script>
</body>
</html>
"""

html = TEMPLATE.replace("__PAYLOAD__", PAYLOAD)
out = ROOT / "index.html"
out.write_text(html)
print(f"wrote {out} ({len(html.encode())} bytes, {len(QUESTIONS)} questions)")
