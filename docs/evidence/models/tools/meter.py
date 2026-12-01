# Local metering proxy: forwards /v1/* to the upstream API and logs token usage per call (never the key).
import http.server, json, ssl, sys, time, urllib.request, urllib.error, os
PORT=int(sys.argv[1]); LOG=sys.argv[2]; UP=os.environ.get("UPSTREAM","https://api.anthropic.com/v1")
ctx=ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt") if os.path.exists("/root/.ccr/ca-bundle.crt") else ssl.create_default_context()
opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), urllib.request.ProxyHandler())
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        body=self.rfile.read(int(self.headers.get("Content-Length",0)))
        path=self.path[len("/v1"):] if self.path.startswith("/v1") else self.path
        req=urllib.request.Request(UP+path,data=body,method="POST")
        for k in ("Authorization","Content-Type","api-key"):
            if self.headers.get(k): req.add_header(k,self.headers[k])
        t0=time.time(); status=0
        for attempt in range(1):
            try:
                r=opener.open(req,timeout=300); data=r.read(); status=r.status
            except urllib.error.HTTPError as e:
                data=e.read(); status=e.code
            except Exception as e:
                data=json.dumps({"error":str(e)}).encode(); status=502
        rec={"ts":t0,"secs":round(time.time()-t0,2),"status":status}
        try:
            j=json.loads(data); u=j.get("usage") or {}
            rec.update(model=j.get("model"),prompt_tokens=u.get("prompt_tokens"),completion_tokens=u.get("completion_tokens"),
                       cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"))
            if status!=200: rec["err"]=str(j)[:300]
        except Exception: rec["err"]=data[:300].decode(errors="replace")
        with open(LOG,"a") as f: f.write(json.dumps(rec)+"\n")
        self.send_response(status); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)
http.server.ThreadingHTTPServer(("127.0.0.1",PORT),H).serve_forever()
