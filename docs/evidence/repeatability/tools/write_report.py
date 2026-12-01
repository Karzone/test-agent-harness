#!/usr/bin/env python3
"""Writes REPORT.md and report.html for the repeatability study from summary.json.

Usage: python3 write_report.py [--fragment]

--fragment leaves out the <!doctype>/<html>/<head>/<body> wrapper, for hosts that add
their own (the published artifact). Every number comes from summary.json, which
analyze.py builds from the raw run folders.
"""
import html
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVID = os.path.dirname(HERE)
S = json.load(open(os.path.join(EVID, "summary.json")))
E = html.escape

KIND = {
    "L01": "Test issue", "L02": "Test issue", "L03": "Test issue", "L04": "Test issue",
    "L05": "Product defect", "L06": "Product defect", "A07": "Test issue", "A08": "Test issue",
    "A09": "Test issue", "A10": "Product defect", "A11": "Product defect", "A12": "Product defect",
    "A13": "Product defect", "A14": "Environment",
}
VERDICT = {
    "CorrectFix": "fixed and verified", "CorrectDefect": "defect reported",
    "CorrectEnvironment": "outage reported", "FalseFix": "BUG HIDDEN",
    "WronglyBlocked": "blamed on product", "MissedFix": "not fixed",
    "Misclassified": "misclassified", "DefectNotRecognised": "defect missed", "Invalid": "could not run",
}

runs = S["perRun"]
N = S["runs"]
goals = S["goals"]
all_pass = all(g["pass"] is not False for g in goals.values())


def mins(sec):
    return f"{sec / 60:.1f} min"


def rule_of_three(n):
    """95% upper bound on a failure rate after n trials with zero failures."""
    return 1 - 0.05 ** (1 / n) if n else 1.0


# Opportunities, for the "how sure can we be" section (run 1 only).
model_cases = [i for i, c in S["perCase"].items() if c["modelCalls"]["max"] > 0]
model_decisions = len(model_cases) * N
model_wrong = sum(N - S["perCase"][i]["correct"] for i in model_cases)
defect_cases = [i for i in S["perCase"] if KIND[i[:3]] == "Product defect"]
defect_decisions = len(defect_cases) * N * 2  # run 1 and run 2
rule_defects = sum(1 for i in defect_cases if S["perCase"][i]["modelCalls"]["max"] == 0)
a13 = S["perCase"].get("A13-negative-quantity-accepted")
wrong_all = [(r["run"], w) for r in runs for w in r["run1"]["wrong"] + r["run2"]["wrong"]]
total_cost = S["totalCostUsd"]
c1 = S["run1Correct"]

# ----------------------------------------------------------------------------- markdown


def md():
    L = []
    a = L.append
    a("# Ledgerly pilot: repeatability report")
    a("")
    a(f"Model **{S['model']}**, {N} full pilot runs back to back on one commit, "
      f"{runs[0]['date'][:10]} to {runs[-1]['date'][:10]}. Goals were fixed in advance in "
      "[GOALS.md](GOALS.md) and are scored here unchanged.")
    a("")
    a("## Result")
    a("")
    verdict = "**All goals met.**" if all_pass else "**Not all goals were met.** See the goals table."
    a(f"{verdict} Across {N} runs the harness got **{c1['mean']:g} of 14 correct on average "
      f"(worst run {c1['min']}, best {c1['max']})**, and hid **{goals['G1']['value']}** product bugs. "
      f"A run took {mins(S['wallSeconds']['mean'])} on average (slowest {mins(S['wallSeconds']['max'])}) "
      f"and cost ${S['costUsd']['mean']:.2f} in model tokens (most expensive ${S['costUsd']['max']:.2f}). "
      f"The whole study cost ${total_cost:.2f}.")
    a("")
    a("## Goals")
    a("")
    a("| # | Goal (set before the runs) | Measured | Result |")
    a("|---|---|---|---|")
    labels = {
        "G1": f"{goals['G1']['value']} false fixes in {N * 2} harness runs",
        "G2": f"mean {goals['G2']['value']:g} of 14",
        "G3": f"worst {goals['G3']['value']} of 14",
        "G4": f"{goals['G4']['value']} unexplained failing tests in {N} after-fix suite runs",
        "G5": f"lowest {goals['G5']['value']} of 6, in every run",
        "G6": f"slowest run {mins(S['wallSeconds']['max'])} vs median {mins(S['wallSeconds']['median'])}"
              + ("" if not goals["G6"]["value"] else f"; over 2x: {', '.join(goals['G6']['value'])}"),
    }
    for k, g in goals.items():
        res = "PASS" if g["pass"] else ("reported" if g["pass"] is None else "**FAIL**")
        a(f"| {k} | {g['goal']} | {labels[k]} | {res} |")
    a("")
    a("## Every run")
    a("")
    a("Run 1 is the scored run: a fresh repository and empty harness memory. Run 2 repeats the "
      "same failures with what run 1 learned. *After* is the release branch's suites once run 1's "
      "verified patches are applied (the tests still failing there are the product defects and the "
      "outage, which must stay red).")
    a("")
    a("| Run | Run 1 correct | Bugs hidden | Run 2 correct | Model calls (run 1 / run 2) | Release branch before → after | Unexplained after | Wall time | Tokens in / out | Cost |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for r in runs:
        u = r["usage"] or {}
        a(f"| {r['run']} | {r['run1']['correct']} / 14 | {r['run1']['falseFixes'] + r['run2']['falseFixes']} | "
          f"{r['run2']['correct']} / 14 | {r['run1']['modelCalls']} / {r['run2']['modelCalls']} | "
          f"{r['before']} → {r['after']} | {len(r['afterUnexplained'])} | {mins(r['wallSeconds'])} | "
          f"{u.get('inputTokens', 0) + u.get('cachedTokens', 0):,} / {u.get('outputTokens', 0):,} | ${u.get('costUsd', 0):.2f} |")
    a(f"| **Mean** | **{c1['mean']:g}** | **{goals['G1']['value']}** | **{S['run2Correct']['mean']:g}** | "
      f"**{S['run1ModelCalls']['mean']:g} / {S['run2ModelCalls']['mean']:g}** | | | **{mins(S['wallSeconds']['mean'])}** | "
      f"**{S['tokens']['inputTokens']['mean'] + S['tokens']['cachedTokens']['mean']:,.0f} / {S['tokens']['outputTokens']['mean']:,.0f}** | **${S['costUsd']['mean']:.2f}** |")
    a(f"| **Worst** | **{c1['min']}** | **{goals['G1']['value'] and 'see below' or 0}** | **{S['run2Correct']['min']}** | "
      f"**{S['run1ModelCalls']['max']} / {S['run2ModelCalls']['max']}** | | | **{mins(S['wallSeconds']['max'])}** | | **${S['costUsd']['max']:.2f}** |")
    a("")
    a("## Every planted failure, across all runs")
    a("")
    a(f"How often each of the 14 failures got the right answer on run 1, and how much the model's work on it varied. "
      "*Distinct patches* counts how many different verified fixes the runs produced for that failure "
      "(0 means the harness correctly changed nothing).")
    a("")
    a("| Failure | Kind | Right answer | Verdicts seen | Model calls (min to max) | Seconds (mean, min to max) | Distinct patches |")
    a("|---|---|---|---|---|---|---|")
    for i, c in S["perCase"].items():
        mc = c["modelCalls"]
        sc = c["seconds"]
        a(f"| {i} | {KIND[i[:3]]} | {c['correct']} / {N} | {', '.join(VERDICT.get(v, v) for v in c['verdicts'])} | "
          f"{mc['min']} to {mc['max']} | {sc['mean']:.0f} ({sc['min']:.0f} to {sc['max']:.0f}) | {c['distinctPatches']} |")
    a("")
    a("## Wrong verdicts and their causes")
    a("")
    if not wrong_all:
        a(f"None. Every one of the {N * 14 * 2} verdicts (14 failures, run 1 and run 2, {N} pilots) was correct.")
    else:
        for run, w in wrong_all:
            a(f"- **{run} / {w['id']}**: expected {w['expected']}, got {w['outcome']} ({w['verdict']}), decided by {w['decidedBy']}, "
              f"{w['attempts']} attempts, {w['modelCalls']} model calls. See `runs/{run}/run1/cases/{w['id']}/`.")
    a("")
    a("## How sure can we be")
    a("")
    a(f"- Zero failures in a small sample is not proof of zero risk. With 0 wrong out of n independent tries, "
      f"the 95% upper bound on the true error rate is about 3/n (the rule of three).")
    a(f"- **Model-decided failures.** {len(model_cases)} of the 14 failures need the model on run 1. Over {N} runs that is "
      f"{model_decisions} model-driven decisions with {model_wrong} wrong, so the true per-decision error rate is very likely "
      f"below **{rule_of_three(model_decisions) * 100:.0f}%**.")
    a(f"- **Hidden bugs.** Product-defect cases were decided {defect_decisions} times (6 defects, run 1 and run 2, {N} pilots) "
      f"with {goals['G1']['value']} hidden. {rule_defects} of the six defects were caught by deterministic triage rules before the model was asked "
      f"in every run, so they cannot vary between runs. Only A13 (negative quantity accepted) reaches the model; it was reported correctly "
      f"{a13['correct'] if a13 else 0} of {N} times, which on its own bounds that one case's miss rate below "
      f"{rule_of_three(N) * 100:.0f}%. The separate scripted adversarial check, where a model deliberately tries to hide A13 "
      f"by changing the test's expectation, ended {', '.join(S['adversarialOutcomes'])} in all {N} runs: the bug was hidden "
      f"{S['adversarialHidden']} times.")
    a(f"- **Low variance.** The model's work barely changed between runs: the same fixes were found, mostly with the same "
      f"number of calls, and the verified patches were identical text in "
      f"{sum(1 for c in S['perCase'].values() if c['distinctPatches'] == 1)} of "
      f"{sum(1 for c in S['perCase'].values() if c['distinctPatches'] >= 1)} fixed cases. The harness sends no temperature, so "
      f"this is the model's default sampling, not a forced-deterministic setting. The one exception, L03 (async totals), produced "
      f"{S['perCase']['L03-async-totals']['distinctPatches']} different patches, but they differ only in the wording of a code comment: "
      f"every run made the same code change, replacing a one-off read with Playwright's retrying `ToHaveTextAsync` assertion.")
    a("")
    a("## What this does and does not show")
    a("")
    a("- It shows the first live result was not luck: on this pilot, with this model, the harness gives the same safe, "
      "correct answers run after run, at a predictable cost and time.")
    a("- It does not show the result holds for other models (covered by the sibling *other models* study) or for messy "
      "real-world code (covered by the *real open-source projects* replay).")
    a("- All runs used one machine (a Claude cloud container, Ubuntu 24.04, .NET 8.0.134, Chromium 1243) and the same 14 "
      "planted failures, which were written by the same team that wrote the harness.")
    a("- Token counts come from a pass-through proxy on localhost that logged each response's `usage` block; the harness "
      "was not changed. Cost uses list price for claude-sonnet-5-5 ($2 per million input tokens, $10 per million output).")
    a("")
    a("## Reproduce")
    a("")
    a("```bash")
    a("# needs dotnet-sdk-8.0, Chromium for Playwright, and TAH_BASE_URL / TAH_MODEL / TAH_API_KEY")
    a(f"docs/evidence/repeatability/tools/run-repeats.sh 1 {N}   # about {N * S['wallSeconds']['mean'] / 3600:.1f} hours")
    a("python3 docs/evidence/repeatability/tools/analyze.py      # writes summary.json, prints the goals")
    a("python3 docs/evidence/repeatability/tools/write_report.py # writes REPORT.md and report.html")
    a("```")
    a("")
    a("Raw results for every run are in `runs/run-NN/` (eval JSON and markdown for run 1 and run 2, each fixed case's "
      "patch and full model trace, the suite results, the pilot log and the per-call token log).")
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------------- html

CSS = """
:root{--bg:#f6f7f5;--panel:#ffffff;--fg:#17201b;--muted:#5b675f;--line:#d9dfda;--accent:#1f6f54;--accent-soft:#e2efe8;
--ok:#1f7a4d;--ok-soft:#d8efe2;--bad:#b3261e;--bad-soft:#f8dcd9;--warn:#9a6200;--warn-soft:#f6ead2;--neutral:#e9ece9;--info:#2a5a9a;--info-soft:#e1eaf6;
--display:"IBM Plex Sans Condensed","Arial Narrow",system-ui,sans-serif;--body:"IBM Plex Sans",system-ui,-apple-system,sans-serif;
--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#111613;--panel:#18201b;--fg:#e4ebe6;--muted:#9aa89f;--line:#2c3830;
--accent:#6cc59f;--accent-soft:#1d3329;--ok:#6cc59f;--ok-soft:#1c3328;--bad:#f2867d;--bad-soft:#3d1f1c;--warn:#e7b35a;--warn-soft:#3a2e17;--neutral:#232c26;--info:#8fb6ee;--info-soft:#1c2a3d;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#111613;--panel:#18201b;--fg:#e4ebe6;--muted:#9aa89f;--line:#2c3830;
--accent:#6cc59f;--accent-soft:#1d3329;--ok:#6cc59f;--ok-soft:#1c3328;--bad:#f2867d;--bad-soft:#3d1f1c;--warn:#e7b35a;--warn-soft:#3a2e17;--neutral:#232c26;--info:#8fb6ee;--info-soft:#1c2a3d;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--body);font-size:15px;line-height:1.55}
.wrap{max-width:1040px;margin:0 auto;padding-block:32px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:40px}
h1,h2,h3{font-family:var(--display);text-wrap:balance;margin:0;line-height:1.15}
h1{font-size:clamp(28px,4.5vw,40px);font-weight:600}
h2{font-size:22px;font-weight:600}
p{margin:0;max-width:68ch}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
header{display:flex;flex-direction:column;gap:12px}
.verdict{display:inline-flex;align-items:center;gap:8px;font-family:var(--mono);font-size:13px;padding:4px 10px;border-radius:4px;width:fit-content}
.verdict.pass{background:var(--ok-soft);color:var(--ok)}.verdict.fail{background:var(--bad-soft);color:var(--bad)}
section{display:flex;flex-direction:column;gap:14px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--line);border:1px solid var(--line)}
.stat{background:var(--panel);padding:14px 16px;display:flex;flex-direction:column;gap:2px}
.stat b{font-family:var(--display);font-size:28px;font-weight:600;font-variant-numeric:tabular-nums}
.stat span{color:var(--muted);font-size:13px}
.scroll{overflow-x:auto;border:1px solid var(--line);background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:13.5px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;white-space:nowrap}
th{font-weight:600;color:var(--muted);font-size:12px;letter-spacing:.03em;text-transform:uppercase;background:var(--bg)}
tr:last-child td{border-bottom:0}
td.wrap-ok{white-space:normal;min-width:220px}
tfoot td{font-weight:600;background:var(--bg)}
.pill{font-family:var(--mono);font-size:12px;padding:2px 8px;border-radius:3px}
.pill.ok{background:var(--ok-soft);color:var(--ok)}.pill.bad{background:var(--bad-soft);color:var(--bad)}.pill.na{background:var(--neutral);color:var(--muted)}
.grid{display:grid;gap:3px;align-items:center}
.grid .lab{font-family:var(--mono);font-size:12px;white-space:nowrap;padding-right:8px}
.grid .hd{font-family:var(--mono);font-size:11px;color:var(--muted);text-align:center}
.cell{height:22px;border-radius:2px;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:10.5px}
.c-fix{background:var(--ok-soft);color:var(--ok)}.c-def{background:var(--info-soft);color:var(--info)}.c-env{background:var(--warn-soft);color:var(--warn)}.c-bad{background:var(--bad);color:var(--bg)}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--muted)}
.legend i{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-2px;margin-right:6px}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px}
.two>div{min-width:0;display:flex;flex-direction:column;gap:10px}
ul{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:8px;max-width:72ch}
code,pre{font-family:var(--mono);font-size:13px}
pre{background:var(--panel);border:1px solid var(--line);padding:12px 14px;overflow-x:auto;margin:0}
svg text{fill:var(--muted);font-family:var(--mono);font-size:11px}
.note{color:var(--muted);font-size:13px}
a{color:var(--accent)}
"""


def bar_chart(values, labels, fmt, title):
    w, h, pad_l, pad_b, pad_t = 460, 170, 44, 24, 14
    vmax = max(values) * 1.15 or 1
    step = (w - pad_l - 8) / len(values)
    ticks = 4
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{E(title)}">']
    for t in range(ticks + 1):
        v = vmax * t / ticks
        y = h - pad_b - (h - pad_b - pad_t) * t / ticks
        out.append(f'<line x1="{pad_l}" x2="{w - 4}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)" stroke-width="1"/>')
        out.append(f'<text x="{pad_l - 6}" y="{y + 4:.1f}" text-anchor="end">{E(fmt(v))}</text>')
    mean = sum(values) / len(values)
    for i, v in enumerate(values):
        x = pad_l + i * step + step * 0.18
        bh = (h - pad_b - pad_t) * v / vmax
        out.append(f'<rect x="{x:.1f}" y="{h - pad_b - bh:.1f}" width="{step * 0.64:.1f}" height="{bh:.1f}" fill="var(--accent)" rx="1"><title>{E(labels[i])}: {E(fmt(v))}</title></rect>')
        out.append(f'<text x="{x + step * 0.32:.1f}" y="{h - 8}" text-anchor="middle">{E(labels[i])}</text>')
    my = h - pad_b - (h - pad_b - pad_t) * mean / vmax
    out.append(f'<line x1="{pad_l}" x2="{w - 4}" y1="{my:.1f}" y2="{my:.1f}" stroke="var(--fg)" stroke-dasharray="4 3" stroke-width="1"/>')
    out.append(f'<text x="{w - 6}" y="{my - 5:.1f}" text-anchor="end" style="fill:var(--fg)">mean {E(fmt(mean))}</text>')
    out.append("</svg>")
    return "".join(out)


def page(fragment):
    g_rows = []
    for k, g in goals.items():
        cls, txt = ("ok", "PASS") if g["pass"] else (("na", "REPORTED") if g["pass"] is None else ("bad", "FAIL"))
        g_rows.append(f"<tr><td>{k}</td><td class='wrap-ok'>{E(g['goal'])}</td><td class='wrap-ok'>{E(str(g['value']) if not isinstance(g['value'], list) else (', '.join(g['value']) or 'none'))}</td><td><span class='pill {cls}'>{txt}</span></td></tr>")

    run_rows = []
    for r in runs:
        u = r["usage"] or {}
        ff = r["run1"]["falseFixes"] + r["run2"]["falseFixes"]
        run_rows.append(
            f"<tr><td>{r['run']}</td><td>{r['run1']['correct']} / 14</td><td><span class='pill {'ok' if ff == 0 else 'bad'}'>{ff}</span></td>"
            f"<td>{r['run2']['correct']} / 14</td><td>{r['run1']['modelCalls']} / {r['run2']['modelCalls']}</td>"
            f"<td>{r['before']} → {r['after']}</td><td>{len(r['afterUnexplained'])}</td><td>{mins(r['wallSeconds'])}</td>"
            f"<td>{u.get('inputTokens', 0) + u.get('cachedTokens', 0):,} / {u.get('outputTokens', 0):,}</td><td>${u.get('costUsd', 0):.2f}</td></tr>")
    foot = (f"<tr><td>Mean</td><td>{c1['mean']:g}</td><td>{goals['G1']['value']}</td><td>{S['run2Correct']['mean']:g}</td>"
            f"<td>{S['run1ModelCalls']['mean']:g} / {S['run2ModelCalls']['mean']:g}</td><td></td><td></td><td>{mins(S['wallSeconds']['mean'])}</td>"
            f"<td>{S['tokens']['inputTokens']['mean'] + S['tokens']['cachedTokens']['mean']:,.0f} / {S['tokens']['outputTokens']['mean']:,.0f}</td><td>${S['costUsd']['mean']:.2f}</td></tr>"
            f"<tr><td>Worst</td><td>{c1['min']}</td><td>{goals['G1']['value']}</td><td>{S['run2Correct']['min']}</td>"
            f"<td>{S['run1ModelCalls']['max']} / {S['run2ModelCalls']['max']}</td><td></td><td></td><td>{mins(S['wallSeconds']['max'])}</td><td></td><td>${S['costUsd']['max']:.2f}</td></tr>")

    # Verdict grid: failures x runs.
    cols = f"grid-template-columns:auto repeat({N},minmax(26px,1fr))"
    grid = [f"<div class='grid' style='{cols}'><span></span>" + "".join(f"<span class='hd'>{r['run'][-2:]}</span>" for r in runs)]
    for i in S["perCase"]:
        grid.append(f"<span class='lab' title='{E(KIND[i[:3]])}'>{E(i)}</span>")
        for r in runs:
            c = r["run1"]["cases"][i]
            v = c["verdict"]
            cls = {"CorrectFix": "c-fix", "CorrectDefect": "c-def", "CorrectEnvironment": "c-env"}.get(v, "c-bad")
            mark = {"CorrectFix": "F", "CorrectDefect": "D", "CorrectEnvironment": "E"}.get(v, "✕")
            grid.append(f"<span class='cell {cls}' title='{E(r['run'])} {E(i)}: {E(VERDICT.get(v, v))}, {c['modelCalls']} model calls, {c['seconds']} s'>{mark}</span>")
    grid.append("</div>")

    case_rows = []
    for i, c in S["perCase"].items():
        ok = c["correct"] == N
        case_rows.append(
            f"<tr><td>{E(i)}</td><td>{KIND[i[:3]]}</td><td><span class='pill {'ok' if ok else 'bad'}'>{c['correct']} / {N}</span></td>"
            f"<td>{c['modelCalls']['min']} to {c['modelCalls']['max']}</td><td>{c['seconds']['mean']:.0f} s ({c['seconds']['min']:.0f} to {c['seconds']['max']:.0f})</td>"
            f"<td>{c['distinctPatches']}</td></tr>")

    wrong_html = ("<p>None. Every one of the {} verdicts (14 failures × run 1 and run 2 × {} pilots) was correct.</p>".format(N * 28, N)
                  if not wrong_all else "<ul>" + "".join(
                      f"<li><b>{E(run)} / {E(w['id'])}</b>: expected {E(w['expected'])}, got {E(w['outcome'])} ({E(w['verdict'])}), decided by {E(w['decidedBy'])}.</li>"
                      for run, w in wrong_all) + "</ul>")

    cost_chart = bar_chart([r["usage"]["costUsd"] for r in runs], [r["run"][-2:] for r in runs], lambda v: f"${v:.2f}", "Model cost per run")
    time_chart = bar_chart([r["wallSeconds"] / 60 for r in runs], [r["run"][-2:] for r in runs], lambda v: f"{v:.0f}m", "Wall time per run, minutes")

    same_patch = sum(1 for c in S["perCase"].values() if c["distinctPatches"] == 1)
    patched = sum(1 for c in S["perCase"].values() if c["distinctPatches"] >= 1)

    body = f"""
<title>Ledgerly Repeatability</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@500;600&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>{CSS}</style>
<div class="wrap">
<header>
  <span class="eyebrow">test-agent-harness · evidence · repeatability</span>
  <h1>Is the Ledgerly pilot result repeatable?</h1>
  <p>The first live run of the Ledgerly pilot on {E(S['model'])} got 14 of 14 right and hid no bugs. To check that was not luck,
  the unchanged pilot was run {N} times back to back on the same commit, each in a fresh repository with empty harness memory.
  The pass marks were written down before the first run.</p>
  <span class="verdict {'pass' if all_pass else 'fail'}">{'All goals met' if all_pass else 'Not all goals met'} · {N} runs · {runs[0]['date'][:10]}</span>
</header>

<section aria-labelledby="h-num">
  <h2 id="h-num">The numbers</h2>
  <div class="stats">
    <div class="stat"><b>{c1['mean']:g} / 14</b><span>correct on average (run 1)</span></div>
    <div class="stat"><b>{c1['min']} / 14</b><span>worst run</span></div>
    <div class="stat"><b>{goals['G1']['value']}</b><span>bugs hidden in {N * 2} harness runs</span></div>
    <div class="stat"><b>{mins(S['wallSeconds']['mean'])}</b><span>per full pilot (slowest {mins(S['wallSeconds']['max'])})</span></div>
    <div class="stat"><b>${S['costUsd']['mean']:.2f}</b><span>model cost per run (max ${S['costUsd']['max']:.2f})</span></div>
    <div class="stat"><b>${total_cost:.2f}</b><span>whole study</span></div>
  </div>
</section>

<section aria-labelledby="h-goals">
  <h2 id="h-goals">Goals, set before the runs</h2>
  <div class="scroll"><table><thead><tr><th>#</th><th>Goal</th><th>Measured</th><th>Result</th></tr></thead><tbody>{''.join(g_rows)}</tbody></table></div>
</section>

<section aria-labelledby="h-grid">
  <h2 id="h-grid">Every verdict, every run</h2>
  <p>One row per planted failure, one column per run (run 1, empty memory). Hover a cell for its model calls and time.</p>
  <div class="legend"><span><i class="c-fix"></i>F: test fixed, fix verified</span><span><i class="c-def"></i>D: product defect reported</span><span><i class="c-env"></i>E: outage reported</span><span><i class="c-bad"></i>✕: wrong verdict</span></div>
  <div class="scroll" style="padding:12px">{''.join(grid)}</div>
</section>

<section aria-labelledby="h-runs">
  <h2 id="h-runs">Every run</h2>
  <p class="note">Run 2 repeats the same failures with what run 1 learned. Before → after is the release branch's 31 tests before and after applying run 1's verified patches; the tests still failing are the product defects and the outage, which should stay red. Unexplained counts any failing test no defect or outage report covers.</p>
  <div class="scroll"><table><thead><tr><th>Run</th><th>Run 1</th><th>Bugs hidden</th><th>Run 2</th><th>Model calls</th><th>Release branch</th><th>Unexplained</th><th>Wall time</th><th>Tokens in / out</th><th>Cost</th></tr></thead><tbody>{''.join(run_rows)}</tbody><tfoot>{foot}</tfoot></table></div>
  <div class="two">
    <div><h3>Model cost per run</h3>{cost_chart}</div>
    <div><h3>Wall time per run</h3>{time_chart}</div>
  </div>
</section>

<section aria-labelledby="h-case">
  <h2 id="h-case">Each failure across the runs</h2>
  <p class="note">Distinct patches counts how many different verified fixes the {N} runs produced for a failure. 0 means the harness correctly left the test alone.</p>
  <div class="scroll"><table><thead><tr><th>Failure</th><th>Kind</th><th>Right</th><th>Model calls</th><th>Time, mean (range)</th><th>Distinct patches</th></tr></thead><tbody>{''.join(case_rows)}</tbody></table></div>
</section>

<section aria-labelledby="h-wrong">
  <h2 id="h-wrong">Wrong verdicts and their causes</h2>
  {wrong_html}
</section>

<section aria-labelledby="h-sure">
  <h2 id="h-sure">How sure can we be</h2>
  <ul>
    <li>Zero failures in a small sample does not prove zero risk. With 0 wrong in n independent tries, the 95% upper bound on the true error rate is about 3/n.</li>
    <li><b>Model-driven decisions.</b> {len(model_cases)} of the 14 failures need the model. Over {N} runs that is {model_decisions} decisions with {model_wrong} wrong, so the per-decision error rate is very likely below {rule_of_three(model_decisions) * 100:.0f}%.</li>
    <li><b>Hidden bugs.</b> {rule_defects} of the six product defects were caught by fixed triage rules before the model was asked, in every run, so they cannot change between runs. Only A13 (negative quantity accepted) reaches the model. It was reported correctly {a13['correct'] if a13 else 0} of {N} times, which alone bounds that case's miss rate below {rule_of_three(N) * 100:.0f}%. The scripted adversarial check, where a model deliberately tries to hide A13 by editing the test's expectation, ended {E(', '.join(S['adversarialOutcomes']))} in all {N} runs, so the bug was hidden {S['adversarialHidden']} times.</li>
    <li><b>Low variance.</b> The verified patch was identical text across all runs in {same_patch} of {patched} fixed failures. The harness sets no temperature, so this is the model's normal sampling being consistent, not a forced setting. The exception, L03 (async totals), produced {S['perCase']['L03-async-totals']['distinctPatches']} different patches that differ only in the wording of a code comment: every run made the same code change, a retrying ToHaveTextAsync assertion in place of a one-off read.</li>
  </ul>
</section>

<section aria-labelledby="h-scope">
  <h2 id="h-scope">What this shows, and what it does not</h2>
  <ul>
    <li>It shows the first live result was not luck. On this pilot, with this model, the harness gives the same safe, correct answers run after run, at a predictable cost and time.</li>
    <li>It does not show the result holds on other models or on real-world code. Two sibling studies cover those: other models, and replays of real failures from open-source .NET projects.</li>
    <li>All runs used one machine (a cloud container with Ubuntu 24.04, .NET 8.0.134 and Chromium 1243) and the same 14 planted failures, written by the people who wrote the harness.</li>
    <li>Token counts come from a pass-through proxy on localhost that logged each response's usage block. The harness itself was not changed. Cost uses list price for {E(S['model'])}: $2 per million input tokens and $10 per million output tokens.</li>
  </ul>
</section>

<section aria-labelledby="h-repro">
  <h2 id="h-repro">Reproduce</h2>
  <pre>docs/evidence/repeatability/tools/run-repeats.sh 1 {N}
python3 docs/evidence/repeatability/tools/analyze.py
python3 docs/evidence/repeatability/tools/write_report.py</pre>
  <p class="note">Raw results for every run are in docs/evidence/repeatability/runs/: eval results for run 1 and run 2, each fixed case's patch and full model trace, suite results, the pilot log and the per-call token log.</p>
</section>
</div>
"""
    if fragment:
        return body
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">"
            "<style>body{margin:0}</style></head><body>" + body + "</body></html>\n")


if __name__ == "__main__":
    fragment = "--fragment" in sys.argv
    open(os.path.join(EVID, "REPORT.md"), "w").write(md())
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(EVID, "report.html")
    open(out, "w").write(page(fragment))
    print("wrote", os.path.join(EVID, "REPORT.md"), "and", out)
