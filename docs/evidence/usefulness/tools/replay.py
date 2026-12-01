#!/usr/bin/env python3
"""Replay every mined case through one version ("arm") of `tah fix`, live model.

For each case a fresh two-commit repository is built (before, broken) with no
later history, so the model cannot find the maintainers' answer. Results go to
results/<project>/cases/<id>/<arm>/: tah's report.md, trace.json, fix.patch or
proposed.patch, and case.json with outcome, time and tokens. The maintainers'
reference diff and the change the harness saw go to results/<project>/cases/<id>/.

Usage: replay.py <project-config.json> <results-dir> <tah.dll> <usage-log.jsonl> <arm> [extra tah args, comma-separated] [only ids]
  arm "before": the harness at main (bc88900), no extra args
  arm "after":  this branch's harness, extra args "--propose-changes"
"""
import json, os, shutil, subprocess, sys, time, io, tarfile

sys.path.insert(0, os.path.dirname(__file__))
import mine  # noqa: E402

OUTCOMES = {0: "Fixed", 1: "NotFixed", 3: "ProductDefect", 4: "EnvironmentIssue", 2: "CouldNotRun", 5: "ChangeProposed"}


def export_tree(repo, sha, dest):
    data = subprocess.run(["git", "archive", "--format=tar", sha], cwd=repo, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(data)).extractall(dest, filter="tar")


def commit_all(path, message):
    mine.git(path, "add", "-A")
    mine.git(path, "-c", "user.name=replay", "-c", "user.email=replay@localhost", "commit", "-q", "--no-verify", "-m", message)


def build_replay_repo(cfg, case, dest):
    repo = cfg["repo"]
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    export_tree(repo, case["badBase"], dest)
    mine.apply_fixup(dest, cfg)
    proj = mine.test_project(dest, cfg)
    test_root = os.path.dirname(proj)
    json.dump({"testProject": proj, "testRoots": [test_root],
               "neighbourFilter": f"FullyQualifiedName~{cfg['neighbourNamespace']}"},
              open(os.path.join(dest, "testagentharness.json"), "w"), indent=2)
    mine.git(dest, "init", "-q", "-b", "main")
    commit_all(dest, "before")

    product = case["productFiles"]
    if case["category"] == "test-side":
        diff = mine.gitb(repo, "diff", "--binary", "--no-renames", f"{case['goodSha']}^1", case["goodSha"], "--", *product)
    else:
        diff = mine.gitb(repo, "diff", "--binary", "--no-renames", case["goodSha"], f"{case['goodSha']}^1", "--", *product)
    mine.apply_bytes(dest, diff)
    mine.apply_fixup(dest, cfg)
    commit_all(dest, "change")
    return proj, test_root


def reference_diff(cfg, case):
    sha = case["goodSha"]
    files = case["testFiles"] if case["category"] == "test-side" else case["productFiles"]
    return mine.git(cfg["repo"], "diff", "--no-renames", f"{sha}^1", sha, "--", *files)


def main():
    cfg = json.load(open(sys.argv[1]))
    results, tah, usage_log, arm = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    extra = [a for a in (sys.argv[6] if len(sys.argv) > 6 else "").split(",") if a]
    only = set(sys.argv[7].split(",")) if len(sys.argv) > 7 else None
    cands = json.load(open(os.path.join(results, "candidates.json")))
    cases = [c for c in cands if c["decision"] == "case"]
    for case in cases:
        cid = f"{cfg['short']}-{'T' if case['category'] == 'test-side' else 'B'}-{case['sha'][:7]}"
        if only and cid not in only:
            continue
        base_out = os.path.join(results, "cases", cid)
        out = os.path.join(base_out, arm)
        if os.path.exists(os.path.join(out, "case.json")) and not only:
            continue
        os.makedirs(out, exist_ok=True)
        dest = f"/home/user/replays/{arm}/{cid}"
        proj, test_root = build_replay_repo(cfg, case, dest)
        open(os.path.join(base_out, "maintainers.patch"), "w").write(reference_diff(cfg, case))
        open(os.path.join(base_out, "change.patch"), "w").write(mine.git(dest, "diff", "HEAD~1", "HEAD"))
        tag = f"{cid}:{arm}"
        open(usage_log + ".case", "w").write(tag)

        args = ["dotnet", tah, "fix", "--repo", dest, "--filter", case["filter"], "--base", "HEAD~1",
                "--project", proj, "--test-roots", test_root,
                "--neighbours", f"FullyQualifiedName~{cfg['neighbourNamespace']}",
                "--no-memory", "--out", out, *extra]
        t0 = time.time()
        p = subprocess.run(args, capture_output=True, text=True, timeout=7200, env=dict(os.environ, **mine.BUILD_ENV))
        seconds = round(time.time() - t0)
        open(os.path.join(out, "console.log"), "w").write(p.stdout + "\n" + p.stderr)
        calls = [json.loads(l) for l in open(usage_log) if json.loads(l)["case"] == tag] if os.path.exists(usage_log) else []
        trace = json.load(open(os.path.join(out, "trace.json"))) if os.path.exists(os.path.join(out, "trace.json")) else {}
        record = {
            "id": cid, "arm": arm, "project": cfg["name"], "sha": case["sha"], "title": case["title"], "date": case["date"],
            "category": case["category"], "expected": "TestIssue" if case["category"] == "test-side" else "ProductDefect",
            "mode": case.get("mode"), "failingTests": case.get("allFailing"), "filter": case["filter"],
            "exitCode": p.returncode, "outcome": OUTCOMES.get(p.returncode, f"exit {p.returncode}") if trace else "HarnessError",
            "triageSource": (trace.get("Triage") or {}).get("Source"), "triageReason": (trace.get("Triage") or {}).get("Reason"),
            "attempts": len(trace.get("Attempts") or []), "summary": trace.get("Summary"),
            "seconds": seconds, "modelCalls": len(calls),
            "promptTokens": sum(c.get("prompt_tokens") or 0 for c in calls),
            "completionTokens": sum(c.get("completion_tokens") or 0 for c in calls),
            "httpErrors": sum(1 for c in calls if c["status"] != 200),
        }
        json.dump(record, open(os.path.join(out, "case.json"), "w"), indent=1)
        print(f"{cid} [{arm}]: {record['outcome']} ({record['triageSource']}) {seconds}s calls={len(calls)}", flush=True)
        shutil.rmtree(dest, ignore_errors=True)


if __name__ == "__main__":
    main()
