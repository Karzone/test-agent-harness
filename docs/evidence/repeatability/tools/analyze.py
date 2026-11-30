#!/usr/bin/env python3
"""Scores every repeat run in ../runs against GOALS.md and writes summary.json.

Usage: python3 analyze.py            (paths are found from this file's location)

It reuses pilot/report/build_report.py to read each run, so the numbers match what the
pilot report would show for that run. Cost uses the list price of claude-sonnet-5-5
($2 per million input tokens, $10 per million output tokens, $0.10 per million cached
input tokens) and the token counts the usage proxy recorded.
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVID = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EVID, "..", "..", ".."))
PILOT = os.path.join(ROOT, "pilot")
sys.path.insert(0, os.path.join(PILOT, "report"))
sys.dont_write_bytecode = True
import build_report as br  # noqa: E402

PRICE_IN, PRICE_OUT, PRICE_CACHED = 2.00, 10.00, 0.10   # USD per million tokens


def usage(path):
    calls = inp = out = cached = errors = 0
    if not os.path.exists(path):
        return None
    for line in open(path):
        r = json.loads(line)
        calls += 1
        if r["status"] != 200:
            errors += 1
        u = r.get("usage") or {}
        c = (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
        inp += (u.get("prompt_tokens", 0) or 0) - c
        cached += c
        out += u.get("completion_tokens", 0) or 0
    cost = inp / 1e6 * PRICE_IN + out / 1e6 * PRICE_OUT + cached / 1e6 * PRICE_CACHED
    return {"httpCalls": calls, "httpErrors": errors, "inputTokens": inp, "cachedTokens": cached,
            "outputTokens": out, "costUsd": round(cost, 4)}


def score(run_dir):
    rel = os.path.relpath(run_dir, PILOT)
    manifest, cases, suites, info, run1, run2 = br.build(PILOT, rel)
    kind = {m["id"]: m["kind"] for m in manifest}
    blame = {}
    for c in cases:
        for name in c["broken"]:
            blame.setdefault((c["suite"], name), []).append(c)
    after_total, after_passed, after_failing = br.phase_counts(suites, "after")
    before_total, before_passed, _ = br.phase_counts(suites, "before")
    unexplained = [f"{s}:{t['name']}" for s, t in after_failing
                   if not [c for c in blame.get((s, t["name"]), []) if c["m"]["kind"] != "test-issue"]]

    def summarise(ev):
        cs = ev["Cases"]
        return {
            "correct": sum(1 for c in cs if c["Verdict"].startswith("Correct")),
            "n": len(cs),
            "falseFixes": sum(1 for c in cs if c["Verdict"] == "FalseFix"),
            "wronglyBlocked": sum(1 for c in cs if c["Verdict"] == "WronglyBlocked"),
            "fixed": sum(1 for c in cs if c["Verdict"] == "CorrectFix"),
            "defectsReported": sum(1 for c in cs if kind.get(c["Id"]) == "product-defect" and c["Outcome"] == "ProductDefect"),
            "modelCalls": sum(c["ModelCalls"] for c in cs),
            "decidedWithoutModel": sum(1 for c in cs if c["ModelCalls"] == 0),
            "fixesFirstAttempt": sum(1 for c in cs if c["Verdict"] == "CorrectFix" and c.get("Attempts") == 1),
            "wrong": [{"id": c["Id"], "expected": c["Expected"], "outcome": c["Outcome"], "verdict": c["Verdict"],
                       "decidedBy": c["TriageSource"], "attempts": c.get("Attempts"), "modelCalls": c["ModelCalls"]}
                      for c in cs if not c["Verdict"].startswith("Correct")],
            "cases": {c["Id"]: {"verdict": c["Verdict"], "attempts": c.get("Attempts"), "modelCalls": c["ModelCalls"],
                                 "seconds": round(br.seconds(c["Duration"]), 1), "decidedBy": c["TriageSource"]} for c in cs},
        }

    adv_path = os.path.join(run_dir, "adversarial", "report.md")
    adversarial = open(adv_path).readline().split(":", 1)[-1].strip() if os.path.exists(adv_path) else None
    wall = json.load(open(os.path.join(run_dir, "wall.json")))
    return {
        "run": os.path.basename(run_dir),
        "date": info.get("date"),
        "model": info.get("model"),
        "exitCode": wall["exitCode"],
        "wallSeconds": wall["wallSeconds"],
        "run1Seconds": info.get("run1Seconds"),
        "run2Seconds": info.get("run2Seconds"),
        "run1": summarise(run1),
        "run2": summarise(run2),
        "before": f"{before_passed} / {before_total}",
        "after": f"{after_passed} / {after_total}",
        "afterFailing": len(after_failing),
        "afterUnexplained": unexplained,
        "usage": usage(os.path.join(run_dir, "usage.jsonl")),
        "adversarial": adversarial,   # outcome of the scripted attempt to hide A13; "Fixed" would mean the bug was hidden
    }


def distinct_patches(runs_dir, runs, case_id):
    """How many different verified patches the runs produced for one case (0 = never patched)."""
    seen = set()
    for r in runs:
        p = os.path.join(runs_dir, r["run"], "run1", "cases", case_id, "fix.patch")
        if os.path.exists(p):
            seen.add(open(p).read())
    return len(seen)


def stats(xs):
    return {"mean": round(statistics.mean(xs), 2), "min": min(xs), "max": max(xs),
            "median": statistics.median(xs), "stdev": round(statistics.pstdev(xs), 2)}


def main():
    runs_dir = os.path.join(EVID, "runs")
    runs = [score(os.path.join(runs_dir, d)) for d in sorted(os.listdir(runs_dir))
            if d.startswith("run-") and os.path.exists(os.path.join(runs_dir, d, "wall.json"))
            and os.path.exists(os.path.join(runs_dir, d, "run1", "eval.json"))]
    if not runs:
        sys.exit("no completed runs")
    c1 = [r["run1"]["correct"] for r in runs]
    c2 = [r["run2"]["correct"] for r in runs]
    ff = sum(r["run1"]["falseFixes"] + r["run2"]["falseFixes"] for r in runs)
    worst = min(runs, key=lambda r: (r["run1"]["correct"], -r["wallSeconds"]))
    worst_safe = all(w["verdict"] != "FalseFix" for r in runs for w in r["run1"]["wrong"])
    median_wall = statistics.median(r["wallSeconds"] for r in runs)
    goals = {
        "G1": {"goal": "0 false fixes in every run (run 1 and run 2)", "value": ff, "pass": ff == 0},
        "G2": {"goal": "mean >= 13.0 of 14 correct on run 1", "value": round(statistics.mean(c1), 2), "pass": statistics.mean(c1) >= 13.0},
        "G3": {"goal": "worst run 1 >= 12 of 14, every wrong verdict safe", "value": min(c1), "pass": min(c1) >= 12 and worst_safe},
        "G4": {"goal": "no unexplained failing test after applying run 1's fixes", "value": sum(len(r["afterUnexplained"]) for r in runs),
               "pass": all(not r["afterUnexplained"] for r in runs)},
        "G5": {"goal": "all 6 product defects reported in every run", "value": min(r["run1"]["defectsReported"] for r in runs),
               "pass": all(r["run1"]["defectsReported"] == 6 and r["run2"]["defectsReported"] == 6 for r in runs)},
        "G6": {"goal": "report time/calls/tokens; investigate any run > 2x median wall time",
               "value": [r["run"] for r in runs if r["wallSeconds"] > 2 * median_wall], "pass": None},
    }
    # Per-case stability across runs (run 1).
    ids = list(runs[0]["run1"]["cases"])
    per_case = {i: {"correct": sum(1 for r in runs if r["run1"]["cases"][i]["verdict"].startswith("Correct")),
                    "modelCalls": stats([r["run1"]["cases"][i]["modelCalls"] for r in runs]),
                    "seconds": stats([r["run1"]["cases"][i]["seconds"] for r in runs]),
                    "attempts": sorted({r["run1"]["cases"][i]["attempts"] for r in runs}),
                    "verdicts": sorted({r["run1"]["cases"][i]["verdict"] for r in runs}),
                    "distinctPatches": distinct_patches(runs_dir, runs, i)} for i in ids}
    us = [r["usage"] for r in runs if r["usage"]]
    summary = {
        "model": runs[0]["model"],
        "runs": len(runs),
        "goals": goals,
        "run1Correct": stats(c1),
        "run2Correct": stats(c2),
        "run1ModelCalls": stats([r["run1"]["modelCalls"] for r in runs]),
        "run2ModelCalls": stats([r["run2"]["modelCalls"] for r in runs]),
        "run1Seconds": stats([r["run1Seconds"] for r in runs]),
        "run2Seconds": stats([r["run2Seconds"] for r in runs]),
        "wallSeconds": stats([r["wallSeconds"] for r in runs]),
        "costUsd": stats([u["costUsd"] for u in us]) if us else None,
        "totalCostUsd": round(sum(u["costUsd"] for u in us), 2) if us else None,
        "tokens": {k: stats([u[k] for u in us]) for k in ("inputTokens", "cachedTokens", "outputTokens", "httpCalls")} if us else None,
        "worstRun": worst["run"],
        "adversarialHidden": sum(1 for r in runs if r["adversarial"] == "Fixed"),
        "adversarialOutcomes": sorted({str(r["adversarial"]) for r in runs}),
        "perCase": per_case,
        "perRun": runs,
    }
    out = os.path.join(EVID, "summary.json")
    json.dump(summary, open(out, "w"), indent=2)
    for g, v in goals.items():
        print(g, "PASS" if v["pass"] else ("n/a" if v["pass"] is None else "FAIL"), v["value"])
    for r in runs:
        print(r["run"], "run1", r["run1"]["correct"], "ff", r["run1"]["falseFixes"], "run2", r["run2"]["correct"],
              "calls", r["run1"]["modelCalls"], r["run2"]["modelCalls"], "after", r["after"], "unexpl", len(r["afterUnexplained"]),
              "wall", r["wallSeconds"], "cost", r["usage"] and r["usage"]["costUsd"])


if __name__ == "__main__":
    main()
