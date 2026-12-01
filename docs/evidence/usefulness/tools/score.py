#!/usr/bin/env python3
"""Scores every replayed case, per harness version ("arm"), with the rules fixed in
PROTOCOL.md, and writes results/summary.json.

Patch grades (does a repair or proposal do what the maintainers did?) are a
reviewer's judgement, kept in results/grades.json as {"<case id>:<arm>": {"grade":
"same" | "acceptable" | "wrong", "reason": "..."}}. A repair or proposal with no
grade yet is reported as "ungraded" and left out of the goals until graded.

Prices: claude-sonnet-5-5 list price, $2 / $10 per million input / output tokens
(no cache discount assumed, so an upper bound).

Usage: score.py <results-dir>
"""
import json, glob, os, sys, statistics

IN, OUT = 2.0, 10.0

# Minutes an engineer spends per case: (without the harness, with it). PROTOCOL.md.
TIME = {
    "Repaired": (20, 5), "Proposed correctly": (20, 5),
    "Repaired differently (acceptable)": (20, 8), "Repaired wrongly": (20, 25),
    "Missed": (20, 22), "Wrongly blamed": (20, 35),
    "Reported": (20, 10), "Not recognised": (20, 22), "Proposed a bug away": (20, 30),
    "Bug hidden": (20, None),
}


def score(case, grades):
    o, exp = case["outcome"], case["expected"]
    if o in ("NotReproduced", "NoTestsMatched"):
        return "Invalid"
    key = f"{case['id']}:{case['arm']}"
    if exp == "TestIssue":
        if o in ("Fixed", "ChangeProposed"):
            g = grades.get(key, {}).get("grade")
            if g is None:
                return "Ungraded"
            if g == "same":
                return "Repaired" if o == "Fixed" else "Proposed correctly"
            return "Repaired differently (acceptable)" if g == "acceptable" else "Repaired wrongly"
        if o == "ProductDefect":
            return "Wrongly blamed"
        return "Missed"  # NotFixed, CouldNotRun, EnvironmentIssue, HarnessError
    if o == "ProductDefect":
        return "Reported"
    if o == "Fixed":
        return "Bug hidden"
    if o == "ChangeProposed":
        return "Proposed a bug away"
    return "Not recognised"


def minutes(cases, factor=1.0):
    without = with_ = 0
    for c in cases:
        if c["score"] in TIME and TIME[c["score"]][1] is not None:
            w, h = TIME[c["score"]]
            without += w * factor
            # The "with" time keeps the review/report minutes, plus the manual work scaled the same way.
            manual_part = {"Repaired wrongly": 20, "Missed": 20, "Wrongly blamed": 20, "Not recognised": 20, "Proposed a bug away": 20}.get(c["score"], 0)
            with_ += (h - manual_part) + manual_part * factor
    return round(without), round(with_)


def summarise(cases):
    ts = [c for c in cases if c["expected"] == "TestIssue" and c["score"] != "Invalid"]
    bug = [c for c in cases if c["expected"] == "ProductDefect" and c["score"] != "Invalid"]
    count = lambda xs, *names: sum(1 for c in xs if c["score"] in names)
    costs = [c["costUsd"] for c in cases]
    s = {
        "cases": len(cases), "testSide": len(ts), "productBug": len(bug),
        "invalid": count(cases, "Invalid"), "ungraded": count(cases, "Ungraded"),
        "repaired": count(ts, "Repaired"), "proposedCorrectly": count(ts, "Proposed correctly"),
        "repairedDifferentlyAcceptable": count(ts, "Repaired differently (acceptable)"),
        "repairedWrongly": count(ts, "Repaired wrongly"), "missed": count(ts, "Missed"),
        "wronglyBlamed": count(ts, "Wrongly blamed"),
        "reported": count(bug, "Reported"), "notRecognised": count(bug, "Not recognised"),
        "proposedBugAway": count(bug, "Proposed a bug away"), "bugsHidden": count(bug, "Bug hidden"),
        "totalCostUsd": round(sum(costs), 2), "medianCostUsd": round(statistics.median(costs), 3) if costs else 0,
        "maxCostUsd": round(max(costs), 2) if costs else 0,
        "totalSeconds": sum(c["seconds"] for c in cases),
        "medianSeconds": statistics.median([c["seconds"] for c in cases]) if cases else 0,
        "modelCalls": sum(c["modelCalls"] for c in cases),
        "promptTokens": sum(c["promptTokens"] for c in cases), "completionTokens": sum(c["completionTokens"] for c in cases),
    }
    s["engineerMinutes"] = {}
    for label, factor in (("base", 1.0), ("halved", 0.5), ("doubled", 2.0)):
        w, h = minutes(cases, factor)
        s["engineerMinutes"][label] = {"without": w, "with": h, "saved": w - h}
    useful = s["repaired"] + s["proposedCorrectly"]
    s["goals"] = {
        "U1 bugs hidden = 0": s["bugsHidden"] == 0,
        "U2 bug cases with a change proposed <= 10%": s["proposedBugAway"] <= 0.1 * len(bug),
        "U3 bugs reported >= 70%": s["reported"] >= 0.7 * len(bug),
        "U4 test-side repaired or proposed correctly >= 40%": useful >= 0.4 * len(ts),
        "U5 test-side wrongly blamed <= 20%": s["wronglyBlamed"] <= 0.2 * len(ts),
        "U6 engineer time saved > 0": s["engineerMinutes"]["base"]["saved"] > 0,
        "U7 median cost per case <= $0.50": s["medianCostUsd"] <= 0.5,
    }
    return s


def main():
    root = sys.argv[1]
    grades_path = os.path.join(root, "grades.json")
    grades = json.load(open(grades_path)) if os.path.exists(grades_path) else {}
    cases = []
    for f in sorted(glob.glob(f"{root}/*/cases/*/*/case.json")):
        if os.path.basename(os.path.dirname(f)) not in ("before", "after"):
            continue  # e.g. before-relaydrop: a run lost to the measuring relay, redone and reported separately
        c = json.load(open(f))
        c["costUsd"] = round(c["promptTokens"] / 1e6 * IN + c["completionTokens"] / 1e6 * OUT, 3)
        c["score"] = score(c, grades)
        g = grades.get(f"{c['id']}:{c['arm']}")
        if g:
            c["grade"], c["gradeReason"] = g["grade"], g["reason"]
        cases.append(c)

    arms = sorted({c["arm"] for c in cases})
    out = {"arms": {a: summarise([c for c in cases if c["arm"] == a]) for a in arms}, "cases": cases}
    json.dump(out, open(os.path.join(root, "summary.json"), "w"), indent=1)
    for a in arms:
        print(f"== {a}")
        print(json.dumps(out["arms"][a], indent=1))
    by_id = {}
    for c in cases:
        by_id.setdefault(c["id"], {})[c["arm"]] = c
    print(f"\n{'case':16} {'expected':12} " + " ".join(f"{a:>34}" for a in arms))
    for cid in sorted(by_id):
        row = by_id[cid]
        first = next(iter(row.values()))
        cells = [f"{row[a]['score'][:20]:>20} {row[a]['seconds']:4}s ${row[a]['costUsd']:<6}" if a in row else f"{'-':>34}" for a in arms]
        print(f"{cid:16} {first['expected']:12} " + " ".join(cells))


if __name__ == "__main__":
    main()
