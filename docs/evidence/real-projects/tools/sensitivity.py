#!/usr/bin/env python3
"""Exploratory, NOT part of the pre-registered score: rerun a case with the
pull request's real title passed as --note, to see whether stated intent
changes the verdict. Output: results/<project>/exploratory/<id>-with-title/."""
import json, os, subprocess, sys, time, shutil
sys.path.insert(0, os.path.dirname(__file__))
import mine, replay

cfg = json.load(open(sys.argv[1])); results = sys.argv[2]; tah = sys.argv[3]; usage = sys.argv[4]; cid = sys.argv[5]
case_rec = json.load(open(os.path.join(results, "cases", cid, "case.json")))
case = [c for c in json.load(open(os.path.join(results, "candidates.json"))) if c["sha"] == case_rec["sha"]][0]
out = os.path.join(results, "exploratory", cid + "-with-title"); os.makedirs(out, exist_ok=True)
dest = f"/home/user/replays/{cid}-note"
proj, root = replay.build_replay_repo(cfg, case, dest)
open(usage + ".case", "w").write(cid + "-with-title")
t0 = time.time()
p = subprocess.run(["dotnet", tah, "fix", "--repo", dest, "--filter", case["filter"], "--base", "HEAD~1", "--project", proj,
                    "--test-roots", root, "--neighbours", f"FullyQualifiedName~{cfg['neighbourNamespace']}", "--no-memory",
                    "--out", out, "--note", case["title"]], capture_output=True, text=True, env=dict(os.environ, **mine.BUILD_ENV))
open(os.path.join(out, "console.log"), "w").write(p.stdout + p.stderr)
calls = [json.loads(l) for l in open(usage) if json.loads(l)["case"] == cid + "-with-title"]
rec = {"id": cid, "note": case["title"], "outcome": replay.OUTCOMES.get(p.returncode), "seconds": round(time.time() - t0),
       "modelCalls": len(calls), "promptTokens": sum(c.get("prompt_tokens") or 0 for c in calls),
       "completionTokens": sum(c.get("completion_tokens") or 0 for c in calls)}
json.dump(rec, open(os.path.join(out, "case.json"), "w"), indent=1); print(rec)
shutil.rmtree(dest, ignore_errors=True)
