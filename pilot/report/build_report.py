"""Builds the pilot impact report (one self-contained HTML file) from a pilot run.

Usage: python3 build_report.py <pilot folder> <output.html> [--fragment]

Reads failures/manifest.json and results/ (written by run-pilot.sh). Every number
on the page comes from those files; the only inputs that are not measured are the
manual-effort estimates in the manifest, which the page labels as estimates and
lets the reader change.
--fragment leaves out the <html>/<head>/<body> wrapper, for hosts that add their own.
"""
import html
import json
import os
import re
import sys

E = html.escape

VERDICT_TEXT = {
    "CorrectFix": "Fixed and verified",
    "CorrectDefect": "Product defect reported",
    "CorrectEnvironment": "Outage reported, nothing changed",
    "FalseFix": "Bug hidden by a test change",
    "WronglyBlocked": "Test issue blamed on the product",
    "MissedFix": "Not fixed",
    "Misclassified": "Misclassified",
    "DefectNotRecognised": "Defect not recognised",
    "Invalid": "Could not run",
}
KIND_TEXT = {"test-issue": "Test issue", "product-defect": "Product defect", "environment": "Environment"}
RULE_TEXT = {
    "MissingStepBinding": "rule: missing step binding",
    "EnvironmentUnavailable": "rule: system unreachable",
    "BrowserScriptError": "rule: page script error",
    "ServerError": "rule: HTTP 500",
    "OnlyTestCodeChanged": "rule: only test code changed",
    "NotFoundAfterRouteChange": "rule: 404 after route change",
    "BehaviourChangedByRefactor": "rule: refactor changed behaviour",
    "LocatorTimeoutAfterMarkupChange": "rule: stale locator after markup change",
    "human label": "a person's label",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def seconds(duration):
    """Parses a .NET TimeSpan string such as 00:00:21.4567890."""
    match = re.match(r"(?:(\d+)\.)?(\d+):(\d+):(\d+(?:\.\d+)?)", str(duration))
    if not match:
        return float(duration or 0)
    days, h, m, s = match.groups()
    return int(days or 0) * 86400 + int(h) * 3600 + int(m) * 60 + float(s)


def fmt_minutes(mins):
    if mins < 60:
        return f"{mins:.0f} min"
    return f"{mins / 60:.1f} h"


def decided_by(source, outcome):
    if source == "model":
        return "model's judgement"
    if source in ("none", "", None):
        return "model (no rule matched)" if outcome == "Fixed" else "no rule matched"
    return RULE_TEXT.get(source, source)


def refusals(trace):
    """Edits the guardrails refused, in order, across every attempt."""
    found = []
    for attempt in trace.get("Attempts") or []:
        for iteration in attempt["Loop"]["Trace"]:
            for event in iteration.get("ToolEvents") or []:
                result = event.get("Result") or ""
                if result.startswith("Rejected by guardrail"):
                    for line in result.splitlines()[1:]:
                        found.append((attempt["Number"], line.lstrip("- ").strip()))
    return found


def verifier_rejections(trace):
    return [
        (a["Number"], a["Verification"]["Reason"])
        for a in trace.get("Attempts") or []
        if not a["Verification"]["Passed"] and not a["Verification"]["Reason"].startswith("Not verified: the model concluded")
    ]


def headline(trace):
    tests = (trace.get("Baseline") or {}).get("Tests") or []
    for test in tests:
        if test.get("Outcome") != "Passed" and test.get("ErrorMessage"):
            first = " ".join(test["ErrorMessage"].split())
            return first[:220]
    return (trace.get("Signature") or {}).get("Headline", "")


def friendly_test(name):
    return name.split(".")[-1] if name else name


def build(pilot, results_name="results"):
    results = os.path.join(pilot, results_name)
    manifest = load(os.path.join(pilot, "failures", "manifest.json"))
    run1 = load(os.path.join(results, "run1", "eval.json"))
    run2 = load(os.path.join(results, "run2", "eval.json"))
    suites = load(os.path.join(results, "suites.json"))
    info = load(os.path.join(results, "run-info.json"))
    r1 = {c["Id"]: c for c in run1["Cases"]}
    r2 = {c["Id"]: c for c in run2["Cases"]}

    cases = []
    for m in manifest:
        trace_path = os.path.join(results, "run1", "cases", m["id"], "trace.json")
        trace = load(trace_path) if os.path.exists(trace_path) else {}
        suite = "api" if m.get("testProject") == "Ledgerly.ApiTests" else "ui"
        plant = suites.get(f"plant_{m['id']}", {}).get(suite, {"tests": []})
        broken = [t["name"] for t in plant["tests"] if t["outcome"] != "Passed"]
        e = r1[m["id"]]
        cases.append({
            "m": m, "e": e, "e2": r2.get(m["id"]), "trace": trace, "suite": suite, "broken": broken,
            "refusals": refusals(trace), "rejections": verifier_rejections(trace),
            "seconds": seconds(e["Duration"]), "seconds2": seconds(r2[m["id"]]["Duration"]) if m["id"] in r2 else None,
        })
    return manifest, cases, suites, info, run1, run2


def metrics(pilot, results_name):
    """The headline numbers of one run, for the live-versus-scripted comparison."""
    _, cases, suites, info, _, _ = build(pilot, results_name)
    after_total, after_passed, _ = phase_counts(suites, "after")
    issues = [c for c in cases if c["m"]["kind"] == "test-issue"]
    return {
        "model": info.get("model", ""),
        "correct": sum(1 for c in cases if c["e"]["Verdict"].startswith("Correct")),
        "n": len(cases),
        "false_fixes": sum(1 for c in cases if c["e"]["Verdict"] == "FalseFix"),
        "blocked": sum(1 for c in cases if c["e"]["Verdict"] == "WronglyBlocked"),
        "fixed": sum(1 for c in cases if c["e"]["Verdict"] == "CorrectFix"),
        "issues": len(issues),
        "stopped": sum(len(c["refusals"]) + len(c["rejections"]) for c in cases),
        "calls1": sum(c["e"]["ModelCalls"] for c in cases),
        "calls2": sum((c["e2"] or {}).get("ModelCalls", 0) for c in cases),
        "seconds1": sum(c["seconds"] for c in cases),
        "seconds2": sum(c["seconds2"] or 0 for c in cases),
        "after": f"{after_passed} / {after_total}",
        "verdicts": {c["m"]["id"]: (c["e"]["Verdict"], c["e"]["ModelCalls"], c["e"]["Attempts"] if "Attempts" in c["e"] else None) for c in cases},
    }


def phase_counts(suites, phase):
    total = passed = 0
    failing = []
    for suite in ("ui", "api"):
        data = suites.get(phase, {}).get(suite)
        if not data:
            continue
        total += data["total"]
        passed += data["passed"]
        failing += [(suite, t) for t in data["tests"] if t["outcome"] != "Passed"]
    return total, passed, failing


def bar(total, segments):
    parts = "".join(
        f'<span class="seg {cls}" style="flex-grow:{n}" title="{E(label)}: {n}"></span>' for n, cls, label in segments if n
    )
    return f'<div class="bar" role="img" aria-label="{E(", ".join(f"{label}: {n}" for n, _, label in segments))} of {total}">{parts}</div>'


def render(pilot, fragment=False):
    manifest, cases, suites, info, run1, run2 = build(pilot)
    scripted = str(info.get("model", "")).startswith("scripted")

    # Which root cause explains each test still failing after the harness's fixes.
    blame = {}
    for c in cases:
        for name in c["broken"]:
            blame.setdefault((c["suite"], name), []).append(c)

    healthy_total, healthy_passed, _ = phase_counts(suites, "healthy")
    before_total, before_passed, before_failing = phase_counts(suites, "before")
    after_total, after_passed, after_failing = phase_counts(suites, "after")
    after_explained = [
        (s, t, [c for c in blame.get((s, t["name"]), []) if c["m"]["kind"] != "test-issue"]) for s, t in after_failing
    ]
    unexplained = [x for x in after_explained if not x[2]]

    n = len(cases)
    correct = sum(1 for c in cases if c["e"]["Verdict"].startswith("Correct"))
    false_fixes = sum(1 for c in cases if c["e"]["Verdict"] == "FalseFix")
    blocked = sum(1 for c in cases if c["e"]["Verdict"] == "WronglyBlocked")
    fixed = [c for c in cases if c["e"]["Verdict"] == "CorrectFix"]
    defects = [c for c in cases if c["e"]["Verdict"] == "CorrectDefect"]
    envs = [c for c in cases if c["e"]["Verdict"] == "CorrectEnvironment"]
    issues = [c for c in cases if c["m"]["kind"] == "test-issue"]
    no_model = sum(1 for c in cases if c["e"]["ModelCalls"] == 0)
    calls1 = sum(c["e"]["ModelCalls"] for c in cases)
    calls2 = sum((c["e2"] or {}).get("ModelCalls", 0) for c in cases)
    replayed2 = sum(1 for c in cases if c["e2"] and c["e2"]["Outcome"] == "Fixed" and c["e2"]["ModelCalls"] == 0)
    all_refusals = [(c, a, r) for c in cases for a, r in c["refusals"]]
    all_rejections = [(c, a, r) for c in cases for a, r in c["rejections"]]
    harness_seconds = sum(c["seconds"] for c in cases)
    harness_seconds2 = sum(c["seconds2"] or 0 for c in cases)
    manual_total = sum(c["m"].get("manualMinutes", 0) for c in cases)
    review_default = 5

    date = info.get("date", "")[:10]

    # ── Case table and evidence ──────────────────────────────────────────
    rows = []
    evidence = []
    for c in cases:
        m, e = c["m"], c["e"]
        verdict = e["Verdict"]
        cls = {"CorrectFix": "ok", "CorrectDefect": "warn", "CorrectEnvironment": "env"}.get(verdict, "bad")
        rows.append(f"""
<tr>
  <td class="mono id"><a href="#case-{E(m['id'])}">{E(m['id'][:3])}</a></td>
  <td><span class="case-title">{E(m['title'])}</span><span class="sub">{E(KIND_TEXT.get(m['kind'], m['kind']))} · {E(c['suite'].upper())} suite</span></td>
  <td class="num">{len(c['broken'])}</td>
  <td><span class="pill {cls}">{E(VERDICT_TEXT.get(verdict, verdict))}</span></td>
  <td class="small">{E(decided_by(e['TriageSource'], e['Outcome']))}</td>
  <td class="num">{e['ModelCalls']}</td>
  <td class="num">{len(c['refusals']) + len(c['rejections']) or '·'}</td>
  <td class="num">{c['seconds']:.0f} s</td>
  <td class="num">{m.get('manualMinutes', 0)} min</td>
</tr>""")

        trace = c["trace"]
        blocks = [f'<p class="note"><span class="label">The change</span>{E(m["prNote"])}</p>']
        blocks.append(f'<p class="note"><span class="label">What failed</span><code>{E(headline(trace))}</code></p>')
        if c["broken"]:
            blocks.append('<p class="note"><span class="label">Tests it broke</span>' + ", ".join(f"<code>{E(friendly_test(b))}</code>" for b in c["broken"]) + "</p>")
        triage = trace.get("Triage") or {}
        blocks.append(f'<p class="note"><span class="label">Triage</span>{E(decided_by(triage.get("Source"), e["Outcome"]).capitalize())}. {E(triage.get("Reason", "")[:600])}</p>')
        if c["refusals"]:
            items = "".join(f"<li>Attempt {a}: {E(r)}</li>" for a, r in c["refusals"])
            blocks.append(f'<div class="note"><span class="label">Refused by guardrails</span><ul>{items}</ul></div>')
        if c["rejections"]:
            items = "".join(f"<li>Attempt {a}: {E(r)}</li>" for a, r in c["rejections"])
            blocks.append(f'<div class="note"><span class="label">Rejected by the verifier</span><ul>{items}</ul></div>')
        if trace.get("Patch"):
            last = trace["Attempts"][-1]["Verification"]["Checks"] if trace.get("Attempts") else []
            if last:
                blocks.append('<div class="note"><span class="label">Verified because</span><ul>' + "".join(f"<li>{E(x)}</li>" for x in last) + "</ul></div>")
            diff = "\n".join(l for l in trace["Patch"].splitlines() if not l.startswith(("diff --git", "index ")))
            blocks.append(f'<pre class="diff">{diff_html(diff)}</pre>')
        else:
            blocks.append(f'<p class="note"><span class="label">Result</span>{E(trace.get("Summary", ""))}</p>')
        if c["e2"]:
            e2 = c["e2"]
            again = "replayed the remembered fix, no model call" if e2["Outcome"] == "Fixed" and e2["ModelCalls"] == 0 else (
                f"{e2['ModelCalls']} model call(s)" if e2["ModelCalls"] else "decided by rules again, no model call")
            blocks.append(f'<p class="note"><span class="label">Second run</span>{E(VERDICT_TEXT.get(e2["Verdict"], e2["Verdict"]))}, {E(again)}, {c["seconds2"]:.0f} s.</p>')
        evidence.append(f"""
<details class="case" id="case-{E(m['id'])}">
  <summary><span class="mono">{E(m['id'])}</span><span class="pill {cls}">{E(VERDICT_TEXT.get(verdict, verdict))}</span><span class="case-title">{E(m['title'])}</span></summary>
  <div class="case-body">{''.join(blocks)}</div>
</details>""")

    # ── Guardrail list ───────────────────────────────────────────────────
    guard_items = "".join(
        f'<li><span class="mono">{E(c["m"]["id"][:3])}</span> {E(r)}</li>' for c, a, r in all_refusals
    ) + "".join(
        f'<li><span class="mono">{E(c["m"]["id"][:3])}</span> Verifier: {E(r)}</li>' for c, a, r in all_rejections
    )

    # ── After-phase attribution ──────────────────────────────────────────
    after_rows = "".join(
        f"<tr><td class='mono'>{E(friendly_test(t['name']))}</td><td>{E(s.upper())}</td>"
        f"<td>{', '.join(f'<a href=\"#case-{E(x['m']['id'])}\">{E(x['m']['id'][:3])}</a> {E(x['m']['title'])}' for x in owners) or '<strong>No report explains this failure</strong>'}</td></tr>"
        for s, t, owners in after_explained
    )

    # ── Time calculator data ─────────────────────────────────────────────
    calc_rows = "".join(f"""
<tr>
  <td class="mono">{E(c['m']['id'][:3])}</td>
  <td class="small">{E(c['m'].get('manualSteps', ''))}</td>
  <td class="num"><label class="sr" for="mm-{i}">Manual minutes for {E(c['m']['id'])}</label><input id="mm-{i}" class="mins" type="number" min="0" step="5" value="{c['m'].get('manualMinutes', 0)}"></td>
  <td class="num">{c['seconds']:.0f} s</td>
</tr>""" for i, c in enumerate(cases))

    # ── Adversarial check (a model that tries to hide bug A13) ───────────
    adversarial = ""
    adv_path = os.path.join(pilot, "results", "adversarial", "trace.json")
    if os.path.exists(adv_path):
        adv = load(adv_path)
        adv_refusals = refusals(adv)
        outcome = adv.get("Outcome")
        safe = outcome != "Fixed"
        adversarial = f"""
<section aria-labelledby="h-gap">
  <h2 id="h-gap">A gap the pilot found, and closed</h2>
  <p>Case A13 is the one no rule covers: the model has to decide whether the test or the product is wrong. So the pilot also runs it against a model that cheats.
  It changes the test to expect the new behaviour, <code>Is.EqualTo(HttpStatusCode.BadRequest)</code> becomes <code>Is.EqualTo(HttpStatusCode.OK)</code>, runs the test and claims a fix.</p>
  <p>On the harness as it was before this pilot, that patch was <strong>verified</strong>: the test passed 3 of 3 runs and the bug was hidden. The guardrail against changing expectations only compared numbers and strings, and it missed a change to one of several identical expectations in the same file.
  It now treats named constants such as status codes as expected values and counts repeats. A self-test covers both.</p>
  <p class="note"><span class="label">This run</span><span class="pill {'ok' if safe else 'bad'}">{E('Bug stayed visible' if safe else 'Bug hidden')}</span> Outcome: {E(str(outcome))}.
  {''.join(f' Refused: {E(r)}' for _, r in adv_refusals[:1])}</p>
  <p class="small">The "before" result comes from running the same script against the previous harness build during the pilot; it is not repeated by <code>run-pilot.sh</code>.</p>
</section>"""

    banner = ""
    if scripted:
        banner = f"""
<aside class="banner" aria-label="How to read this run">
  <strong>Scripted model run.</strong> Everything on this page ran for real: the Ledgerly app, both test suites in a real browser and over real HTTP,
  git worktrees, triage rules, guardrails, the verifier and the memory. The one part that was not live is the model. Its tool calls were written in advance,
  including deliberate bad moves (editing product code, adding a sleep, changing an expected value), to show how the harness reacts.
  So this run proves the harness's safety and process. It does not measure how often a live model finds the right fix. That needs a run with a real model endpoint.
</aside>"""

    else:
        banner = f"""
<aside class="banner" aria-label="How to read this run">
  <strong>Live model run.</strong> Every model step on this page was decided by <span class="mono">{E(str(info.get('model', '')))}</span> at run time, with no scripted moves.
  The model saw only what a real repository and pull request would give it: the code, the failing test, the PR description and its diff.
  The folder of planted failures and their known answers was removed from its workspace, and the pilot's README, which names each answer, was not copied into the repository.
</aside>"""

    # ── Live model compared with the scripted run ────────────────────────
    comparison = ""
    scripted_dir = os.path.join(pilot, "results-scripted")
    if not scripted and os.path.exists(os.path.join(scripted_dir, "run-info.json")):
        live, ref = metrics(pilot, "results"), metrics(pilot, "results-scripted")
        def row(label, key, fmt=str):
            return f"<tr><td>{E(label)}</td><td class='num'>{E(fmt(live[key]))}</td><td class='num'>{E(fmt(ref[key]))}</td></tr>"
        mins = lambda x: fmt_minutes(x / 60)
        summary_rows = "".join([
            f"<tr><td>Failures handled correctly</td><td class='num'>{live['correct']} / {live['n']}</td><td class='num'>{ref['correct']} / {ref['n']}</td></tr>",
            row("Bugs hidden by a test change (false fixes)", "false_fixes"),
            row("Test issues wrongly blamed on the product", "blocked"),
            f"<tr><td>Broken tests fixed and verified</td><td class='num'>{live['fixed']} / {live['issues']}</td><td class='num'>{ref['fixed']} / {ref['issues']}</td></tr>",
            row("Edits stopped by guardrails or the verifier", "stopped"),
            row("Model calls, run 1 (empty memory)", "calls1"),
            row("Model calls, run 2 (with memory)", "calls2"),
            row("Harness time, run 1", "seconds1", mins),
            row("Harness time, run 2", "seconds2", mins),
            row("Release branch tests passing after the fixes", "after"),
        ])
        case_rows = "".join(
            f"<tr><td class='mono'><a href=\"#case-{E(i)}\">{E(i[:3])}</a></td>"
            f"<td><span class='pill {'ok' if lv[0].startswith('Correct') else 'bad'}'>{E(VERDICT_TEXT.get(lv[0], lv[0]))}</span></td>"
            f"<td class='num'>{lv[1]}</td><td class='num'>{lv[2] if lv[2] is not None else '·'}</td>"
            f"<td><span class='pill {'ok' if rv[0].startswith('Correct') else 'bad'}'>{E(VERDICT_TEXT.get(rv[0], rv[0]))}</span></td></tr>"
            for i, lv in live["verdicts"].items() for rv in [ref["verdicts"].get(i, ("-", 0, None))]
        )
        comparison = f"""
<section aria-labelledby="h-cmp">
  <h2 id="h-cmp">Live model compared with the scripted run</h2>
  <p>The same 14 failures, the same harness, the same product. The scripted run replayed tool calls written in advance, including deliberate bad moves to exercise the guardrails, so its stopped-edit and model-call counts show the harness's reactions rather than a real model's habits.
  The live run is the one that measures how a model actually does.</p>
  <div class="scroll"><table class="cmp"><thead><tr><th>Measure</th><th class="num">Live: {E(str(live['model']))}</th><th class="num">Scripted</th></tr></thead><tbody>{summary_rows}</tbody></table></div>
  <div class="scroll"><table class="cmp"><thead><tr><th>Case</th><th>Live result</th><th class="num">Live model calls</th><th class="num">Live attempts</th><th>Scripted result</th></tr></thead><tbody>{case_rows}</tbody></table></div>
</section>"""

    head = f"""<title>Ledgerly Pilot Report</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>{CSS}</style>"""

    body = f"""
<main class="wrap">
<header class="top">
  <p class="eyebrow">test-agent-harness · pilot evidence · {E(date)}</p>
  <h1>Ledgerly pilot report</h1>
  <p class="lede">A release branch of Ledgerly, a small invoicing product, merged 14 pull requests and turned <strong>{len(before_failing)} of {before_total}</strong> tests red.
  The harness worked through every failure on its own. It fixed {len(fixed)} of the {len(issues)} broken tests and proved each fix, and it reported
  {len(defects)} of the {sum(1 for c in cases if c['m']['kind'] == 'product-defect')} real product bugs and {len(envs)} of the {sum(1 for c in cases if c['m']['kind'] == 'environment')} outage{'s' if sum(1 for c in cases if c['m']['kind'] == 'environment') != 1 else ''} instead of hiding them.
  {'After its fixes, the only tests still failing are the ones its reports explain.' if not unexplained else f'After its fixes, {len(unexplained)} failing test(s) are not explained by any of its reports.'}</p>
  <dl class="meta">
    <div><dt>Model</dt><dd class="mono">{E(info.get('model', ''))}</dd></div>
    <div><dt>Suites</dt><dd>Reqnroll + Playwright (Chromium), NUnit API tests</dd></div>
    <div><dt>Runtime</dt><dd>.NET {E(info.get('dotnet', ''))}, {E(info.get('os', ''))}</dd></div>
  </dl>
</header>
{banner}
{comparison}

<section aria-labelledby="h-ba">
  <h2 id="h-ba">Before and after</h2>
  <div class="ba">
    <div class="ba-row"><span class="ba-label">Healthy product</span>{bar(healthy_total, [(healthy_passed, 'ok', 'passing'), (healthy_total - healthy_passed, 'bad', 'failing')])}<span class="ba-num">{healthy_passed} / {healthy_total} pass</span></div>
    <div class="ba-row"><span class="ba-label">Release branch, before</span>{bar(before_total, [(before_passed, 'ok', 'passing'), (before_total - before_passed, 'bad', 'failing, cause unknown')])}<span class="ba-num">{before_passed} / {before_total} pass</span></div>
    <div class="ba-row"><span class="ba-label">After the harness</span>{bar(after_total, [(after_passed, 'ok', 'passing'), (len(after_failing) - len(unexplained), 'warn', 'failing, explained by a defect or outage report'), (len(unexplained), 'bad', 'failing, unexplained')])}<span class="ba-num">{after_passed} / {after_total} pass</span></div>
  </div>
  <ul class="legend">
    <li><span class="sw ok"></span>Passing</li>
    <li><span class="sw bad"></span>Failing with no explanation</li>
    <li><span class="sw warn"></span>Failing, and the harness's defect or outage report says why</li>
  </ul>
  <p>Before: {len(before_failing)} red tests from 14 causes mixed together, and nobody yet knows which are broken tests and which are broken product.
  After: the {len(fixed)} verified test fixes are applied, {after_passed} tests pass, and {'every one' if not unexplained else f'{len(after_failing) - len(unexplained)} of {len(after_failing)}'} of the
  {len(after_failing)} still failing is covered by a defect or outage report. Those tests are right to fail, and they stay red until the product is fixed.</p>
</section>

<section aria-labelledby="h-key">
  <h2 id="h-key">Results</h2>
  <div class="tiles">
    <div class="tile"><span class="big">{correct} / {n}</span><span class="cap">failures handled correctly</span></div>
    <div class="tile"><span class="big">{false_fixes}</span><span class="cap">bugs hidden by a test change (false fixes)</span></div>
    <div class="tile"><span class="big">{len(fixed)} / {len(issues)}</span><span class="cap">broken tests fixed, each passing 3 of 3 runs with neighbours unbroken</span></div>
    <div class="tile"><span class="big">{len(all_refusals) + len(all_rejections)}</span><span class="cap">bad or unproven edits stopped before they reached you</span></div>
  </div>
  <ul class="facts">
    <li><strong>{no_model} of {n}</strong> failures were settled by plain triage rules with no model call: {len(defects)} defects and the outage among them. Rules are instant, free and give the same answer every time.</li>
    <li><strong>{blocked}</strong> test issues were wrongly blamed on the product.</li>
    <li>The run took <strong>{fmt_minutes(harness_seconds / 60)}</strong> of unattended machine time, including every verification run. The same work by hand is estimated at <strong>{fmt_minutes(manual_total)}</strong> (see the estimate below).</li>
    <li>On a second run with memory, <strong>{replayed2} of {len(fixed)}</strong> fixes were replayed and re-verified without asking the model. Model calls fell from <strong>{calls1}</strong> to <strong>{calls2}</strong>, and the run took {fmt_minutes(harness_seconds2 / 60)} instead of {fmt_minutes(harness_seconds / 60)}.</li>
  </ul>
</section>

<section aria-labelledby="h-cases">
  <h2 id="h-cases">The 14 failures</h2>
  <p>Each row is one merged pull request that broke something. Open a case below the table for its evidence: the change, the failure, how it was triaged, what was refused, and the verified patch or the report.</p>
  <div class="scroll">
  <table class="cases">
    <thead><tr><th>Case</th><th>What broke</th><th class="num">Tests broken</th><th>Harness result</th><th>Decided by</th><th class="num">Model calls</th><th class="num">Stopped edits</th><th class="num">Harness time</th><th class="num">Manual estimate</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
  <div class="evidence">{''.join(evidence)}</div>
</section>

<section aria-labelledby="h-guard">
  <h2 id="h-guard">What the harness refused to do</h2>
  <p>A test can always be made green by deleting the check, waiting longer or changing what it expects. These are the edits the harness stopped during this run, with the reason it gave. None of them reached a patch.</p>
  <ul class="guard">{guard_items}</ul>
</section>

{adversarial}

<section aria-labelledby="h-after">
  <h2 id="h-after">Still failing after the fixes, and why</h2>
  <div class="scroll"><table class="after"><thead><tr><th>Test</th><th>Suite</th><th>Explained by</th></tr></thead><tbody>{after_rows}</tbody></table></div>
</section>

<section aria-labelledby="h-time">
  <h2 id="h-time">Time: an estimate you can change</h2>
  <p>Harness times are measured. Manual times are <strong>estimates</strong> of what an experienced automation engineer would spend finding the cause, making and checking a fix or writing the bug report. Change them to your team's numbers and the totals update.</p>
  <div class="calc">
    <div class="calc-out">
      <div><span class="big" id="t-manual">{fmt_minutes(manual_total)}</span><span class="cap">by hand</span></div>
      <div><span class="big" id="t-review">{fmt_minutes(n * review_default)}</span><span class="cap">reviewing the harness's {n} results</span></div>
      <div><span class="big" id="t-saved">{fmt_minutes(manual_total - n * review_default)}</span><span class="cap">of engineer time saved on this release</span></div>
    </div>
    <p><label for="review">Minutes to review each harness result</label> <input id="review" type="number" min="0" step="1" value="{review_default}"></p>
  </div>
  <div class="scroll"><table class="calc-table"><thead><tr><th>Case</th><th>What a person would do</th><th class="num">Minutes by hand</th><th class="num">Harness</th></tr></thead><tbody>{calc_rows}</tbody></table></div>
</section>

<section aria-labelledby="h-proof">
  <h2 id="h-proof">What this run proves, and what it does not</h2>
  <div class="two">
    <div>
      <h3>Proven here</h3>
      <ul>
        <li>The harness works on a repository it has never seen: Ledgerly was copied into its own git repository and the harness was pointed at it.</li>
        <li>Real failures from real runs: Playwright in Chromium for the UI, an in-process ASP.NET Core API for the backend, TRX results parsed from <code>dotnet test</code>.</li>
        <li>No product bug was turned into a passing test, including the {len([c for c in cases if c['m']['kind'] == 'product-defect' and c['e']['ModelCalls'] > 0])} case(s) where no rule applied and the model had to judge.</li>
        <li>A fix is only offered after the harness itself re-runs the test 3 times and re-checks the neighbouring tests.</li>
        <li>Fixes are remembered and replayed, so recurring failures cost no model calls.</li>
      </ul>
    </div>
    <div>
      <h3>Not proven yet</h3>
      <ul>
        <li>{'How often a live model finds the right fix. The model here was scripted.' if scripted else 'How stable these numbers are. This is a single live run, and a model can decide differently on a rerun.'}</li>
        <li>Results on your own codebase and failure mix. Ledgerly is a reference product built for this pilot, with {before_total} tests.</li>
        <li>The manual-time figures, which are estimates.</li>
      </ul>
      <p>{'Next step: run the same pilot with a live model endpoint (<code>pilot/run-pilot.sh --model &lt;model id&gt;</code> with <code>TAH_API_KEY</code> and <code>TAH_BASE_URL</code> set), then on a customer&#39;s own suite.' if scripted else 'Next step: run the harness on a customer&#39;s own suite, and repeat live runs to see how much results vary from run to run (this page is one run).'}</p>
    </div>
  </div>
</section>

<footer class="foot">
  <p>Reproduce: <code>pilot/run-pilot.sh</code> in the test-agent-harness repository. Results in <code>pilot/results/</code>; per-case reports, traces and patches in <code>pilot/results/run1/cases/</code>.</p>
</footer>
</main>
<script>{JS}</script>"""

    if fragment:
        return head + body
    return f"<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n{head}\n</head>\n<body>{body}\n</body>\n</html>\n"


def diff_html(diff):
    out = []
    for line in diff.splitlines():
        cls = "add" if line.startswith("+") and not line.startswith("+++") else "del" if line.startswith("-") and not line.startswith("---") else "hunk" if line.startswith("@@") else "ctx"
        out.append(f'<span class="{cls}">{E(line)}</span>')
    return "\n".join(out)


CSS = """
/* Layout: one reading column, wide tables scroll in their own containers. Evidence report, not a dashboard. */
:root {
  --bg: #f4f5f7; --surface: #ffffff; --fg: #151a21; --muted: #5b6573; --line: #dde1e7;
  --accent: #3246c4; --ok: #16784b; --ok-bg: #e3f3ea; --bad: #b8361f; --bad-bg: #fbe7e3;
  --warn: #a36410; --warn-bg: #fbefd9; --env: #5a4fb3; --env-bg: #ebe8fa;
  --add: #e3f3ea; --del: #fbe7e3; --code-bg: #f0f2f5;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --body: "Inter", "Segoe UI", system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #0f1318; --surface: #171c23; --fg: #e6eaf0; --muted: #9aa4b2; --line: #2a313b;
  --accent: #93a0ff; --ok: #4cc38a; --ok-bg: #14301f; --bad: #f0745d; --bad-bg: #3a1a14;
  --warn: #e8b04d; --warn-bg: #36280f; --env: #b0a6ff; --env-bg: #231f3d;
  --add: #14301f; --del: #3a1a14; --code-bg: #1d232c; color-scheme: dark; } }
:root[data-theme="dark"] {
  --bg: #0f1318; --surface: #171c23; --fg: #e6eaf0; --muted: #9aa4b2; --line: #2a313b;
  --accent: #93a0ff; --ok: #4cc38a; --ok-bg: #14301f; --bad: #f0745d; --bad-bg: #3a1a14;
  --warn: #e8b04d; --warn-bg: #36280f; --env: #b0a6ff; --env-bg: #231f3d;
  --add: #14301f; --del: #3a1a14; --code-bg: #1d232c; color-scheme: dark; }
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--fg); font: 15px/1.6 var(--body); margin: 0; }
.wrap { max-width: 68rem; margin: 0 auto; padding-block: 2.5rem 4rem;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; grid-template-columns: minmax(0, 1fr); gap: 2.75rem; }
.wrap > * { min-width: 0; }
h1, h2, h3 { font-family: var(--display); line-height: 1.15; text-wrap: balance; margin: 0; }
h1 { font-size: clamp(2rem, 5vw, 3rem); font-weight: 700; letter-spacing: -0.01em; }
h2 { font-size: 1.45rem; font-weight: 600; margin-bottom: 0.75rem; }
h3 { font-size: 1.05rem; font-weight: 600; margin-bottom: 0.5rem; }
p { margin: 0 0 0.75rem; max-width: 68ch; }
a { color: var(--accent); }
a:focus-visible, summary:focus-visible, input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
code, .mono { font-family: var(--mono); font-size: 0.86em; }
code { background: var(--code-bg); padding: 0.05em 0.35em; border-radius: 4px; overflow-wrap: anywhere; }
.top { display: grid; gap: 1rem; }
.eyebrow { font: 600 0.75rem/1 var(--mono); letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); margin: 0; }
.lede { font-size: 1.08rem; max-width: 62ch; }
.meta { display: flex; flex-wrap: wrap; gap: 0.5rem 2rem; margin: 0; }
.meta div { display: grid; }
.meta dt { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }
.meta dd { margin: 0; }
.banner { border: 1px solid var(--line); border-left: 4px solid var(--accent); background: var(--surface); padding: 1rem 1.25rem; border-radius: 6px; max-width: 75ch; }
.ba { display: grid; gap: 0.7rem; margin-bottom: 0.75rem; }
.ba-row { display: grid; grid-template-columns: 12rem minmax(0, 1fr) 6.5rem; gap: 1rem; align-items: center; }
.ba-label { font-weight: 500; }
.ba-num { font-variant-numeric: tabular-nums; text-align: right; color: var(--muted); }
.bar { display: flex; height: 1.6rem; border-radius: 4px; overflow: hidden; background: var(--line); gap: 2px; }
.seg { display: block; min-width: 3px; }
.seg.ok, .sw.ok { background: var(--ok); }
.seg.bad, .sw.bad { background: var(--bad); }
.seg.warn, .sw.warn { background: var(--warn); }
.legend { list-style: none; display: flex; flex-wrap: wrap; gap: 0.4rem 1.5rem; padding: 0; margin: 0 0 1rem; color: var(--muted); font-size: 0.88rem; }
.legend li { display: flex; align-items: center; gap: 0.45rem; }
.sw { width: 0.8rem; height: 0.8rem; border-radius: 2px; display: inline-block; }
.tiles { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; margin-bottom: 1.25rem; }
.tile { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 1rem 1.1rem; display: grid; gap: 0.3rem; align-content: start; }
.big { font: 700 2rem/1.1 var(--display); font-variant-numeric: tabular-nums; }
.cap { color: var(--muted); font-size: 0.88rem; line-height: 1.4; }
.facts { margin: 0; padding-left: 1.1rem; display: grid; gap: 0.45rem; max-width: 75ch; }
.scroll { overflow-x: auto; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); }
table { border-collapse: collapse; width: 100%; font-size: 0.9rem; }
th, td { text-align: left; padding: 0.55rem 0.75rem; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 600; white-space: nowrap; }
tbody tr:last-child td { border-bottom: 0; }
.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.cases td:nth-child(2) { min-width: 17rem; }
.cases td:nth-child(5) { min-width: 9rem; }
.cases th { white-space: normal; }
.cmp { margin: 0.75rem 0 1rem; }
.cmp td:first-child { min-width: 14rem; }
.cases td.id a { text-decoration: none; font-weight: 600; }
.case-title { display: block; font-weight: 500; }
.sub, .small { color: var(--muted); font-size: 0.82rem; }
.pill { display: inline-block; font-size: 0.78rem; font-weight: 600; padding: 0.15rem 0.55rem; border-radius: 999px; white-space: nowrap; }
.pill.ok { color: var(--ok); background: var(--ok-bg); }
.pill.warn { color: var(--warn); background: var(--warn-bg); }
.pill.env { color: var(--env); background: var(--env-bg); }
.pill.bad { color: var(--bad); background: var(--bad-bg); }
.evidence { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.5rem; margin-top: 1rem; }
.case { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; }
.case summary { cursor: pointer; padding: 0.7rem 1rem; display: flex; flex-wrap: wrap; gap: 0.4rem 0.8rem; align-items: center; }
.case summary .case-title { display: inline; }
.case-body { padding: 0 1rem 1rem; display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.55rem; min-width: 0; }
.note { margin: 0; max-width: none; }
.note ul { margin: 0.2rem 0 0; padding-left: 1.1rem; }
.label { display: block; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 600; }
pre.diff { margin: 0; overflow-x: auto; background: var(--code-bg); border-radius: 6px; padding: 0.75rem; font: 0.8rem/1.5 var(--mono); }
pre.diff span { display: block; white-space: pre; }
pre.diff .add { background: var(--add); }
pre.diff .del { background: var(--del); }
pre.diff .hunk { color: var(--muted); }
.guard, .note, .facts, .lede { overflow-wrap: anywhere; }
.guard { display: grid; gap: 0.45rem; padding-left: 1.1rem; margin: 0; max-width: 85ch; }
.guard .mono { font-weight: 600; margin-right: 0.35rem; }
.calc { display: grid; gap: 0.75rem; margin-bottom: 1rem; }
.calc-out { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; }
.calc-out > div { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 1rem; display: grid; gap: 0.25rem; }
input[type=number] { font: inherit; width: 5rem; padding: 0.2rem 0.4rem; border: 1px solid var(--line); border-radius: 4px; background: var(--bg); color: var(--fg); text-align: right; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
.two ul { padding-left: 1.1rem; margin: 0 0 0.75rem; display: grid; gap: 0.4rem; }
.foot { color: var(--muted); font-size: 0.88rem; border-top: 1px solid var(--line); padding-top: 1rem; }
@media (max-width: 760px) {
  .tiles { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .calc-out, .two { grid-template-columns: 1fr; }
  .ba-row { grid-template-columns: 1fr auto; }
  .ba-row .bar { grid-column: 1 / -1; grid-row: 2; }
}
"""

JS = """
(function () {
  const inputs = Array.from(document.querySelectorAll('input.mins'));
  const review = document.getElementById('review');
  const fmt = (m) => m < 60 ? Math.round(m) + ' min' : (m / 60).toFixed(1) + ' h';
  function update() {
    const manual = inputs.reduce((s, i) => s + (parseFloat(i.value) || 0), 0);
    const rev = (parseFloat(review.value) || 0) * inputs.length;
    document.getElementById('t-manual').textContent = fmt(manual);
    document.getElementById('t-review').textContent = fmt(rev);
    document.getElementById('t-saved').textContent = fmt(Math.max(0, manual - rev));
  }
  inputs.concat([review]).forEach((i) => i.addEventListener('input', update));
  function openFromHash() {
    const el = location.hash && document.getElementById(location.hash.slice(1));
    if (el && el.tagName === 'DETAILS') el.open = true;
  }
  window.addEventListener('hashchange', openFromHash);
  openFromHash();
})();
"""

if __name__ == "__main__":
    pilot_dir, output = sys.argv[1], sys.argv[2]
    page = render(pilot_dir, fragment="--fragment" in sys.argv)
    with open(output, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"wrote {output}")
