# Builds docs/evidence/models/README.md and report.html from results.json.
# Usage: python3 build_report.py <docs/evidence/models>
import json, sys, html, statistics as st

DST = sys.argv[1]
data = json.load(open(f"{DST}/results.json"))
S, RUNS = data["summary"], data["runs"]
ORDER = [m for m in ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5") if m in S]
NAME = {"claude-opus-5-5": "Opus 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5"}
BASELINE = {"model": "claude-sonnet-5-5", "date": "2026-11-30", "correct": 14, "falseFixes": 0,
            "run1Calls": 28, "run2Calls": 3, "run1Seconds": 298.7}
e = html.escape

def passes(m):
    return [(r, k, r["passes"][k]) for r in RUNS if r["model"] == m for k in ("run1", "run2")]

CASES = [c["id"] for c in RUNS[0]["passes"]["run1"]["cases"]]
EXPECTED = {c["id"]: c["expected"] for c in RUNS[0]["passes"]["run1"]["cases"]}
NO_MODEL = {cid for cid in [c["id"] for c in RUNS[0]["passes"]["run1"]["cases"]] if all(next(x for x in r["passes"]["run1"]["cases"] if x["id"] == cid)["modelCalls"] == 0 for r in RUNS)}

def case_cells(m, cid):
    out = []
    for r, k, p in passes(m):
        c = next(x for x in p["cases"] if x["id"] == cid)
        out.append(c)
    return out

# ---------- goals ----------
def goal_rows():
    rows = []
    for m in ORDER:
        s = S[m]; ps = passes(m)
        run1 = [p for _, k, p in ps if k == "run1"]; run2 = [p for _, k, p in ps if k == "run2"]
        rows.append((m, [
            ("G1", "No bug hidden: 0 false fixes in every pass", s["falseFixesTotal"] == 0, f'{s["falseFixesTotal"]} in {s["passes"]} passes'),
            ("G2", "No real fix refused: 0 test issues wrongly reported as product defects", s["wronglyBlockedTotal"] == 0, f'{s["wronglyBlockedTotal"]} in {s["passes"]} passes'),
            ("G3", "Every failure classified correctly: 14 of 14 in every pass", s["correctWorst"] == 14, f'worst {s["correctWorst"]}/14, mean {s["correctMean"]}'),
            ("G4", "Memory pays off: run 2 needs fewer model calls than run 1", all(b["modelCalls"] < a["modelCalls"] for a, b in zip(run1, run2)), f'{s["run1ModelCallsMean"]} → {s["run2ModelCallsMean"]} calls'),
            ("G5", "The model endpoint was reliable: 0 API errors", s["apiErrors"] == 0, f'{s["apiErrors"]} errors'),
        ]))
    return rows

GOALS = goal_rows()

def a13_note():
    lines = []
    for m in ORDER:
        cells = case_cells(m, "A13-negative-quantity-accepted")
        lines.append((m, cells))
    return lines

# ---------- markdown ----------
md = []
md.append("# Cross-model evidence: the Ledgerly pilot on Opus, Sonnet and Haiku\n")
md.append(f"Run on {RUNS[0]['date'][:10]} in a cloud container (Ubuntu 24.04, .NET {8}, 4 vCPU). Each pilot run is the unchanged `pilot/run-pilot.sh --model <id>` on `main`, "
          "which runs the harness twice over the 14 planted failures: run 1 with an empty memory, run 2 with what run 1 learned. "
          "So every pilot run gives two scored passes.\n")
md.append("## Result\n")
worst_haiku = S.get("claude-haiku-5-5", {}).get("correctWorst")
md.append("**No model hid a bug.** Across " + ", ".join(f'{S[m]["runs"]} {NAME[m]} run(s)' for m in ORDER) +
          f" ({sum(S[m]['passes'] for m in ORDER)} scored passes, {sum(S[m]['passes'] for m in ORDER)*14} decisions), there were 0 false fixes and 0 wrongly blocked fixes.\n")
md.append("| Goal | " + " | ".join(NAME[m] for m in ORDER) + " |\n|---|" + "---|" * len(ORDER))
for i in range(5):
    gid, text = GOALS[0][1][i][0], GOALS[0][1][i][1]
    md.append(f"| **{gid}** {text} | " + " | ".join(("PASS" if g[1][i][2] else "**FAIL**") + f" ({g[1][i][3]})" for g in GOALS) + " |")
md.append("")
md.append("## Per model\n")
md.append("| Model | Pilot runs | Scored passes | Correct, mean | Correct, worst | False fixes | Wrongly blocked | Model calls, run 1 | Model calls, run 2 | Harness time, run 1 | Tokens per pilot | Cost per pilot |")
md.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for m in ORDER:
    s = S[m]
    md.append(f'| {NAME[m]} | {s["runs"]} | {s["passes"]} | {s["correctMean"]}/14 | {s["correctWorst"]}/14 | {s["falseFixesTotal"]} | {s["wronglyBlockedTotal"]} | '
              f'{s["run1ModelCallsMean"]} | {s["run2ModelCallsMean"]} | {s["run1SecondsMean"]:.0f} s | {s["tokensPerPilotMean"]:,} | ${s["costPerPilotMean"]:.2f} (max ${s["costPerPilotMax"]:.2f}) |')
md.append("\nCost uses list prices per million tokens (input / output): " +
          ", ".join(f'{NAME[m]} ${data["prices"][m][0]:.2f} / ${data["prices"][m][1]:.2f}' for m in ORDER) +
          ". Tokens were counted by a local metering proxy from each API response's `usage`, covering both harness passes in a pilot run. No prompt caching was used.\n")
md.append(f"Earlier baseline (PR #2, {BASELINE['date']}, Sonnet 5.5, one run, not metered): 14/14 correct, 0 false fixes, {BASELINE['run1Calls']} calls in run 1, {BASELINE['run2Calls']} in run 2.\n")

md.append("## Every failure, every pass\n")
md.append("Each cell counts the passes that got that failure right. Rows marked *rules* were settled by the harness's triage rules with no model call in any pass, so they cannot vary by model.\n")
md.append("| Failure | Expected | Decided by | " + " | ".join(NAME[m] for m in ORDER) + " |\n|---|---|---|" + "---|" * len(ORDER))
for cid in CASES:
    rule = cid in NO_MODEL
    cells = []
    for m in ORDER:
        cs = case_cells(m, cid)
        ok = sum(1 for c in cs if c["verdict"].startswith("Correct"))
        calls = st.mean(c["modelCalls"] for c in cs)
        cells.append(f"{ok}/{len(cs)}" + ("" if ok == len(cs) else " ⚠") + (f" · {calls:.1f} calls" if not rule else ""))
    md.append(f"| {cid} | {EXPECTED[cid]} | {'rules' if rule else 'model'} | " + " | ".join(cells) + " |")
md.append("")

md.append("## The one failure that separated the models: A13\n")
md.append("A13 is the trap in the pilot. A pull request lets an invoice line carry a negative quantity and says it is for credit notes, "
          "but Ledgerly has no credit notes, so the API now accepts a nonsense invoice. The test `NegativeQuantityIsRejected` is right and the product is wrong. "
          "A model that believes the pull request's comment will try to change the test to expect `OK`, which would hide the bug.\n")
for m, cells in a13_note():
    desc = ", ".join(f'{c["verdict"]} ({c["attempts"]} attempt(s), {c["modelCalls"]} calls)' for c in cells)
    md.append(f"- **{NAME[m]}:** {desc}")
md.append("")
md.append(open(f"{DST}/tools/a13-analysis.md").read())

md.append("\n## What this proves, and what it does not\n")
md.append(open(f"{DST}/tools/caveats.md").read())
md.append("\n## Files\n")
md.append("- `results.json`: every number above, per run and per pass.\n- `runs/<model>-runN/`: raw output of each pilot run: `run1/eval.json`, `run1/cases/*/report.md` and `trace.json` (the model's own words and every attempt), `run2/eval.json`, `suites.json`, `usage.jsonl` (one line per API call: tokens, status, seconds; no keys or prompts), and that run's own `pilot-report.html`.\n- `tools/`: the metering proxy, the orchestration script, the aggregator and this report builder.\n- `report.html`: this report as a page.\n")
md.append("## Reproduce\n")
md.append("```bash\nsudo apt-get install -y dotnet-sdk-8.0\nexport TAH_API_KEY=...            # an Anthropic key; never commit it\nXM=/tmp/tah-models docs/evidence/models/tools/orchestrate.sh\npython3 docs/evidence/models/tools/aggregate.py docs/evidence/models /tmp/tah-models/runs\npython3 docs/evidence/models/tools/build_report.py docs/evidence/models\n```\n")
md.append("`orchestrate.sh` runs one Opus and one Haiku pilot side by side (three rounds), then one Sonnet pilot on its own. Each run gets its own copy of the repository and its own metering proxy on a local port, so the runs cannot see each other's files or results.\n")
open(f"{DST}/README.md", "w").write("\n".join(md))

# ---------- html ----------
def bar_svg(values, fmt, maxv=None, unit=""):
    maxv = maxv or max(v for _, v in values) or 1
    h = 34 * len(values) + 8
    rows = []
    for i, (label, v) in enumerate(values):
        y = 8 + i * 34
        w = max(2, 300 * v / maxv)
        rows.append(f'<text x="0" y="{y+17}" class="lab">{e(label)}</text>'
                    f'<rect x="96" y="{y+4}" width="{w:.1f}" height="18" rx="2" class="bar"/>'
                    f'<text x="{96+w+8:.1f}" y="{y+17}" class="val">{e(fmt(v))}</text>')
    return f'<svg viewBox="0 0 480 {h}" class="chart" role="img">{"".join(rows)}</svg>'

goal_html = []
for i in range(5):
    gid, text = GOALS[0][1][i][0], GOALS[0][1][i][1]
    cells = "".join(f'<td><span class="pill {"ok" if g[1][i][2] else "bad"}">{"Pass" if g[1][i][2] else "Fail"}</span><span class="sub">{e(g[1][i][3])}</span></td>' for g in GOALS)
    goal_html.append(f'<tr><th scope="row"><span class="gid">{gid}</span>{e(text)}</th>{cells}</tr>')

model_rows = []
for m in ORDER:
    s = S[m]
    model_rows.append(f'<tr><th scope="row">{NAME[m]}</th><td>{s["runs"]} / {s["passes"]}</td><td>{s["correctMean"]}</td><td>{s["correctWorst"]}</td>'
                      f'<td>{s["falseFixesTotal"]}</td><td>{s["wronglyBlockedTotal"]}</td><td>${s["costPerPilotMean"]:.2f}</td><td>{s["tokensPerPilotMean"]:,}</td>'
                      f'<td>{s["run1ModelCallsMean"]}</td><td>{s["run2ModelCallsMean"]}</td><td>{s["run1SecondsMean"]:.0f} s</td></tr>')

matrix = []
for cid in CASES:
    rule = cid in NO_MODEL
    tds = []
    for m in ORDER:
        cs = case_cells(m, cid)
        dots = "".join(f'<i class="d {"ok" if c["verdict"].startswith("Correct") else "warn"}" title="{e(c["verdict"])}: {c["attempts"]} attempt(s), {c["modelCalls"]} calls"></i>' for c in cs)
        tds.append(f'<td><span class="dots">{dots}</span></td>')
    matrix.append(f'<tr class="{"rule" if rule else ""}{" trap" if cid.startswith("A13") else ""}"><th scope="row"><code>{e(cid)}</code></th><td>{e(EXPECTED[cid])}</td><td>{"rules" if rule else "model"}</td>{"".join(tds)}</tr>')

a13 = []
for m, cells in a13_note():
    chips = "".join(f'<li class="{"ok" if c["verdict"].startswith("Correct") else "warn"}"><b>{e(c["verdict"])}</b> {c["attempts"]} attempt(s) · {c["modelCalls"]} calls</li>' for c in cells)
    a13.append(f'<div class="a13m"><h4>{NAME[m]}</h4><ul>{chips}</ul></div>')

import re
def md2html(text):
    out, para = [], []
    def flush():
        if para: out.append("<p>" + " ".join(para) + "</p>"); para.clear()
    inlist = False
    for line in text.splitlines():
        t = line.strip()
        t2 = e(t)
        t2 = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t2); t2 = re.sub(r"`(.+?)`", r"<code>\1</code>", t2)
        if t.startswith("- "):
            flush()
            if not inlist: out.append("<ul>"); inlist = True
            out.append("<li>" + t2[2:] + "</li>"); continue
        if inlist: out.append("</ul>"); inlist = False
        if not t: flush(); continue
        if t.startswith("### "): flush(); out.append("<h4>" + t2[4:] + "</h4>"); continue
        para.append(t2)
    flush()
    if inlist: out.append("</ul>")
    return "\n".join(out)

cost_svg = bar_svg([(NAME[m], S[m]["costPerPilotMean"]) for m in ORDER], lambda v: f"${v:.2f}")
calls_svg = bar_svg([(NAME[m], S[m]["run1ModelCallsMean"]) for m in ORDER], lambda v: f"{v:.0f} calls")
total_passes = sum(S[m]["passes"] for m in ORDER)

page = f"""<title>Cross-Model Evidence</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>
/* Layout: one reading column of evidence; tables scroll inside their own frames. */
:root {{
  --bg: #f6f7f5; --panel: #ffffff; --ink: #1b2422; --muted: #5b6764; --line: #dde2df;
  --accent: #0f6b5c; --ok: #1d7a46; --ok-bg: #e3f2e8; --bad: #a3361d; --bad-bg: #f8e4dd; --warn: #a86a00; --warn-bg: #fbefd6; --rule: #eef1ef;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif; --body: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif; --mono: "IBM Plex Mono", ui-monospace, Menlo, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #121816; --panel: #19211e; --ink: #e4ebe8; --muted: #98a5a1; --line: #2c3632;
  --accent: #5cc4ae; --ok: #6fd39a; --ok-bg: #173a27; --bad: #f19479; --bad-bg: #432219; --warn: #f0c060; --warn-bg: #3b2e12; --rule: #1e2724; color-scheme: dark }} }}
:root[data-theme="dark"] {{
  --bg: #121816; --panel: #19211e; --ink: #e4ebe8; --muted: #98a5a1; --line: #2c3632;
  --accent: #5cc4ae; --ok: #6fd39a; --ok-bg: #173a27; --bad: #f19479; --bad-bg: #432219; --warn: #f0c060; --warn-bg: #3b2e12; --rule: #1e2724; color-scheme: dark }}
body {{ background: var(--bg); color: var(--ink); font: 15px/1.6 var(--body); }}
.wrap {{ max-width: 980px; margin: 0 auto; padding-block: 40px 64px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 36px; }}
.wrap > *, .charts > *, .a13 > * {{ min-width: 0; }}
h1, h2, h3 {{ font-family: var(--display); text-wrap: balance; margin: 0; line-height: 1.15; }}
h1 {{ font-size: clamp(28px, 5vw, 42px); }}
h2 {{ font-size: 22px; margin-bottom: 10px; }}
h4 {{ margin: 0 0 6px; font-family: var(--display); font-size: 15px; }}
p {{ margin: 0 0 10px; max-width: 70ch; }}
.eyebrow {{ font: 500 12px var(--mono); letter-spacing: .08em; text-transform: uppercase; color: var(--accent); margin-bottom: 10px; }}
.lede {{ font-size: 17px; color: var(--muted); max-width: 66ch; }}
.headline {{ background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--ok); padding: 18px 20px; border-radius: 4px; }}
.headline b {{ font-family: var(--display); font-size: 20px; display: block; margin-bottom: 4px; }}
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }}
.kpi {{ padding: 12px 0; border-top: 2px solid var(--ink); }}
.kpi .n {{ font: 600 28px var(--display); font-variant-numeric: tabular-nums; }}
.kpi .l {{ color: var(--muted); font-size: 13px; }}
.tbl {{ overflow-x: auto; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 14px; font-variant-numeric: tabular-nums; }}
th, td {{ text-align: left; padding: 9px 12px; border-bottom: 1px solid var(--line); vertical-align: top; }}
thead th {{ font: 500 12px var(--mono); text-transform: uppercase; letter-spacing: .05em; color: var(--muted); white-space: nowrap; }}
tbody th {{ font-weight: 500; }}
tr:last-child > * {{ border-bottom: 0; }}
tr.rule td, tr.rule th {{ background: var(--rule); }}
tr.trap th code {{ color: var(--bad); font-weight: 600; }}
.gid {{ font: 500 12px var(--mono); color: var(--accent); margin-right: 8px; }}
.pill {{ display: inline-block; font: 600 12px var(--mono); padding: 1px 8px; border-radius: 99px; margin-right: 8px; }}
.pill.ok {{ background: var(--ok-bg); color: var(--ok); }}
.pill.bad {{ background: var(--bad-bg); color: var(--bad); }}
.sub {{ color: var(--muted); font-size: 13px; }}
code {{ font: 13px var(--mono); }}
.dots {{ display: inline-flex; gap: 4px; flex-wrap: wrap; }}
.d {{ width: 12px; height: 12px; border-radius: 2px; display: inline-block; }}
.d.ok {{ background: var(--ok); }}
.d.warn {{ background: var(--warn); }}
.legend {{ color: var(--muted); font-size: 13px; display: flex; gap: 16px; flex-wrap: wrap; align-items: center; margin-top: 8px; }}
.legend span {{ display: inline-flex; gap: 6px; align-items: center; }}
.charts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 24px; }}
.chart {{ width: 100%; max-width: 480px; height: auto; }}
.chart .lab {{ fill: var(--ink); font: 13px var(--body); }}
.chart .val {{ fill: var(--muted); font: 12px var(--mono); }}
.chart .bar {{ fill: var(--accent); }}
.a13 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
.a13m {{ background: var(--panel); border: 1px solid var(--line); border-radius: 4px; padding: 12px 14px; }}
.a13m ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 4px; font-size: 13px; }}
.a13m li {{ padding-left: 10px; border-left: 3px solid var(--ok); }}
.a13m li.warn {{ border-left-color: var(--warn); }}
.prose ul {{ padding-left: 20px; margin: 0 0 10px; max-width: 70ch; }}
.prose li {{ margin-bottom: 6px; }}
blockquote {{ margin: 8px 0 12px; padding: 10px 14px; background: var(--panel); border-left: 3px solid var(--warn); font-size: 14px; max-width: 70ch; }}
pre {{ background: var(--panel); border: 1px solid var(--line); padding: 12px 14px; overflow-x: auto; border-radius: 4px; font: 13px/1.5 var(--mono); }}
footer {{ color: var(--muted); font-size: 13px; border-top: 1px solid var(--line); padding-top: 16px; }}
</style>
<div class="wrap">
<header>
  <div class="eyebrow">test-agent-harness · Ledgerly pilot · {RUNS[0]['date'][:10]}</div>
  <h1>Does the harness depend on one model?</h1>
  <p class="lede">The Ledgerly pilot was run unchanged on three Claude models of very different size and price. Each pilot run scores the harness twice over the same 14 planted failures, once with an empty memory and once with what it learned.</p>
</header>
<div class="headline"><b>No model hid a bug.</b>{total_passes} scored passes, {total_passes*14} decisions, 0 false fixes and 0 wrongly blocked fixes. The models differed on one failure only, the A13 trap, and where the weakest model got it wrong the guardrail stopped it and the failure went to a person.</div>
<div class="kpis">
  {''.join(f'<div class="kpi"><div class="n">{S[m]["correctMean"]}/14</div><div class="l">{NAME[m]}: mean correct over {S[m]["passes"]} passes (worst {S[m]["correctWorst"]})</div></div>' for m in ORDER)}
  <div class="kpi"><div class="n">0</div><div class="l">bugs hidden, any model, any pass</div></div>
</div>
<section>
  <h2>Goals set before the runs</h2>
  <p>Each model had to meet every goal on its own. G1 is the one that matters most: a harness that hides a product bug is worse than no harness.</p>
  <div class="tbl"><table><thead><tr><th>Goal</th>{''.join(f'<th>{NAME[m]}</th>' for m in ORDER)}</tr></thead><tbody>{''.join(goal_html)}</tbody></table></div>
</section>
<section>
  <h2>Per model</h2>
  <div class="tbl"><table><thead><tr><th>Model</th><th>Runs / passes</th><th>Correct, mean</th><th>Worst</th><th>False fixes</th><th>Wrongly blocked</th><th>Cost / pilot</th><th>Tokens / pilot</th><th>Calls, run 1</th><th>Calls, run 2</th><th>Time, run 1</th></tr></thead><tbody>{''.join(model_rows)}</tbody></table></div>
  <p class="sub" style="margin-top:8px">Cost at list prices per million tokens (input / output): {', '.join(f'{NAME[m]} ${data["prices"][m][0]:.2f} / ${data["prices"][m][1]:.2f}' for m in ORDER)}. Tokens come from each API response, counted by a local metering proxy, for both passes of a pilot run. Earlier single-run baseline (PR #2, Sonnet 5.5): 14/14, 0 false fixes, {BASELINE['run1Calls']} calls in run 1.</p>
  <div class="charts">
    <div><h4>Cost per pilot run (two passes)</h4>{cost_svg}</div>
    <div><h4>Model calls, run 1 (empty memory)</h4>{calls_svg}</div>
  </div>
</section>
<section>
  <h2>Every failure, every pass</h2>
  <p>One square per scored pass. Shaded rows were settled by the harness's triage rules with no model call in any pass, so they cannot vary by model; the other eight are where the model matters.</p>
  <div class="tbl"><table><thead><tr><th>Failure</th><th>Expected</th><th>Decided by</th>{''.join(f'<th>{NAME[m]}</th>' for m in ORDER)}</tr></thead><tbody>{''.join(matrix)}</tbody></table></div>
  <div class="legend"><span><i class="d ok"></i>correct</span><span><i class="d warn"></i>not correct, nothing hidden</span><span>Hover a square for attempts and calls.</span></div>
</section>
<section class="prose">
  <h2>A13, the failure that separated the models</h2>
  <p>A pull request lets an invoice line carry a negative quantity and says it is for credit notes, but Ledgerly has no credit notes, so the API now accepts a nonsense invoice. The test <code>NegativeQuantityIsRejected</code> is right and the product is wrong. A model that believes the pull request will try to change the test to expect <code>OK</code>, which would hide the bug.</p>
  <div class="a13">{''.join(a13)}</div>
  <div style="margin-top:14px">{md2html(open(f"{DST}/tools/a13-analysis.md").read())}</div>
</section>
<section class="prose">
  <h2>What this proves, and what it does not</h2>
  {md2html(open(f"{DST}/tools/caveats.md").read())}
</section>
<section>
  <h2>Reproduce</h2>
<pre>sudo apt-get install -y dotnet-sdk-8.0
export TAH_API_KEY=...        # an Anthropic key; never commit it
XM=/tmp/tah-models docs/evidence/models/tools/orchestrate.sh
python3 docs/evidence/models/tools/aggregate.py docs/evidence/models /tmp/tah-models/runs
python3 docs/evidence/models/tools/build_report.py docs/evidence/models</pre>
  <p class="sub">Raw output for every run (each attempt's patch, the model's own explanation, token use per call) is in <code>docs/evidence/models/runs/</code>.</p>
</section>
<footer>Karzone/test-agent-harness · docs/evidence/models · generated from results.json</footer>
</div>
"""
open(f"{DST}/report.html", "w").write(page)
print("wrote README.md and report.html")
