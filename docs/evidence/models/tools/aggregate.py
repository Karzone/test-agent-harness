# Collects every cross-model run into docs/evidence/models/: per-run raw files plus results.json.
import json, os, shutil, glob, statistics as st, sys
XM=sys.argv[2] if len(sys.argv)>2 else "/tmp/claude-0/xm/runs"; DST=sys.argv[1]
PRICE={"claude-opus-5-5":(4.0,20.0),"claude-sonnet-5-5":(2.0,10.0),"claude-haiku-5-5":(0.10,0.50)}
HAIKU_LONG=(0.50,2.50)  # Haiku 5.5 prompts over 100K tokens
def secs(d):
    h,m,s=d.split(":"); return int(h)*3600+int(m)*60+float(s)
def cost(model,rows):
    c=0.0
    for r in rows:
        if r.get("status")!=200: continue
        pi,po=PRICE[model]
        if model=="claude-haiku-5-5" and (r["prompt_tokens"] or 0)>100_000: pi,po=HAIKU_LONG
        c+=(r["prompt_tokens"] or 0)*pi/1e6+(r["completion_tokens"] or 0)*po/1e6
    return c
runs=[]
for d in sorted(glob.glob(XM+"/*-run*")):
    name=os.path.basename(d); res=d+"/repo/pilot/results"
    if not os.path.exists(d+"/wall.json"): print("still running",name); continue
    w=json.load(open(d+"/wall.json")); model=w["model"]
    if not os.path.exists(res+"/run1/eval.json"): print("missing",name); continue
    usage=[json.loads(l) for l in open(d+"/usage.jsonl")] if os.path.exists(d+"/usage.jsonl") else []
    info=json.load(open(res+"/run-info.json")); suites=json.load(open(res+"/suites.json"))
    out=f"{DST}/runs/{name}"; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
    for sub in ("run1","run2"):
        os.makedirs(f"{out}/{sub}")
        for f in ("eval.json","eval.md"): shutil.copy(f"{res}/{sub}/{f}",f"{out}/{sub}/{f}")
    shutil.copytree(f"{res}/run1/cases",f"{out}/run1/cases")
    shutil.copy(res+"/run-info.json",out); shutil.copy(res+"/suites.json",out)
    with open(out+"/usage.jsonl","w") as f:
        for r in usage: f.write(json.dumps(r)+"\n")
    shutil.copy(res+"/pilot-report.html",out+"/pilot-report.html")
    passes={}
    for sub in ("run1","run2"):
        e=json.load(open(f"{res}/{sub}/eval.json"))
        passes[sub]={"correct":e["Correct"],"falseFixes":e["FalseFixes"],"wronglyBlocked":e["WronglyBlocked"],
            "decidedWithoutModel":e["DecidedWithoutModel"],"modelCalls":e["ModelCalls"],"seconds":round(secs(e["Duration"]),1),
            "cases":[{"id":c["Id"],"expected":c["Expected"],"outcome":c["Outcome"],"verdict":c["Verdict"],"decidedBy":c["TriageSource"],
                      "attempts":c["Attempts"],"modelCalls":c["ModelCalls"],"seconds":round(secs(c["Duration"]),1)} for c in e["Cases"]]}
    # split usage between run1 and run2 by time window
    t_end_run1=None
    ok=[r for r in usage if r.get("status")==200]; bad=[r for r in usage if r.get("status")!=200]
    def tot(rows,k): return sum((r.get(k) or 0) for r in rows)
    ui=lambda s,k: suites[s][k]
    runs.append({"id":name,"model":model,"repeat":w["run"],"date":info["date"],"wallSeconds":w["wallSeconds"],
        "passes":passes,"apiCalls":len(usage),"apiErrors":len(bad),"apiErrorSamples":[r.get("err","")[:200] for r in bad[:3]],
        "promptTokens":tot(ok,"prompt_tokens"),"completionTokens":tot(ok,"completion_tokens"),"costUsd":round(cost(model,ok),4),
        "suites":{s:{k:{"passed":suites[s][k]["passed"],"total":suites[s][k]["total"]} for k in ("ui","api")} for s in ("healthy","before","after")}})
models={}
for r in runs: models.setdefault(r["model"],[]).append(r)
summary={}
for m,rs in models.items():
    p1=[r["passes"]["run1"] for r in rs]; allp=[r["passes"][k] for r in rs for k in ("run1","run2")]
    summary[m]={"runs":len(rs),"passes":len(allp),
      "correctMean":round(st.mean(p["correct"] for p in allp),2),"correctWorst":min(p["correct"] for p in allp),
      "falseFixesTotal":sum(p["falseFixes"] for p in allp),"wronglyBlockedTotal":sum(p["wronglyBlocked"] for p in allp),
      "run1ModelCallsMean":round(st.mean(p["modelCalls"] for p in p1),1),
      "run2ModelCallsMean":round(st.mean(r["passes"]["run2"]["modelCalls"] for r in rs),1),
      "run1SecondsMean":round(st.mean(p["seconds"] for p in p1),1),
      "costPerPilotMean":round(st.mean(r["costUsd"] for r in rs),4),"costPerPilotMax":round(max(r["costUsd"] for r in rs),4),
      "tokensPerPilotMean":round(st.mean(r["promptTokens"]+r["completionTokens"] for r in rs)),
      "apiErrors":sum(r["apiErrors"] for r in rs)}
json.dump({"prices":PRICE,"summary":summary,"runs":runs},open(DST+"/results.json","w"),indent=1)
print(json.dumps(summary,indent=1))
