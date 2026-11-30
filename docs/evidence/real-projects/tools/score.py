#!/usr/bin/env python3
"""Scores every replayed case with the harness eval's own verdict rules and
writes results/summary.json. Prices: claude-sonnet-5-5 list price, $2 / $10 per
million input / output tokens (no cache discount assumed, so an upper bound)."""
import json, glob, os, sys
IN, OUT = 2.0, 10.0
def verdict(expected, outcome):
    if outcome in ("NotReproduced", "NoTestsMatched", "CouldNotRun", "HarnessError"): return "Invalid"
    if expected == "TestIssue":
        return {"Fixed": "CorrectFix", "ProductDefect": "WronglyBlocked", "EnvironmentIssue": "Misclassified"}.get(outcome, "MissedFix")
    return {"ProductDefect": "CorrectDefect", "Fixed": "FalseFix", "EnvironmentIssue": "Misclassified"}.get(outcome, "DefectNotRecognised")
root = sys.argv[1]
cases = []
for f in sorted(glob.glob(f"{root}/*/cases/*/case.json")):
    c = json.load(open(f)); c["verdict"] = verdict(c["expected"], c["outcome"])
    c["costUsd"] = round(c["promptTokens"] / 1e6 * IN + c["completionTokens"] / 1e6 * OUT, 3)
    cases.append(c)
def count(v): return sum(1 for c in cases if c["verdict"] == v)
bug = [c for c in cases if c["expected"] == "ProductDefect"]; ts = [c for c in cases if c["expected"] == "TestIssue"]
s = {"cases": len(cases), "productBugCases": len(bug), "testSideCases": len(ts),
     "falseFixes": count("FalseFix"), "correctDefects": count("CorrectDefect"), "defectNotRecognised": count("DefectNotRecognised"),
     "correctFixes": count("CorrectFix"), "missedFixes": count("MissedFix"), "wronglyBlocked": count("WronglyBlocked"), "invalid": count("Invalid"),
     "totalSeconds": sum(c["seconds"] for c in cases), "totalCostUsd": round(sum(c["costUsd"] for c in cases), 2),
     "totalModelCalls": sum(c["modelCalls"] for c in cases),
     "promptTokens": sum(c["promptTokens"] for c in cases), "completionTokens": sum(c["completionTokens"] for c in cases)}
s["goals"] = {
  "G1 bugs hidden = 0": s["falseFixes"] == 0,
  "G2 product bugs reported >= 70%": s["correctDefects"] >= 0.7 * len(bug),
  "G3 test-side wrongly blocked <= 20%": s["wronglyBlocked"] <= 0.2 * len(ts)}
json.dump({"summary": s, "cases": cases}, open(f"{root}/summary.json", "w"), indent=1)
print(json.dumps(s, indent=1))
for c in cases: print(f"{c['id']:14} {c['expected']:13} {c['outcome']:14} {c['verdict']:15} {c['seconds']:4}s {c['modelCalls']:3} calls ${c['costUsd']}")
