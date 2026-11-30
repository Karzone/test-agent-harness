#!/usr/bin/env python3
"""Local pass-through proxy that records token usage for each model call.

The harness has no token accounting of its own, so the repeatability runs point
TAH_BASE_URL at this proxy. It forwards each POST unchanged to the real endpoint
(UPSTREAM_BASE_URL) and appends one JSON line per call to USAGE_LOG with the
status, latency and the response's `usage` block. It never logs headers, so the
API key is never written anywhere.

    UPSTREAM_BASE_URL=https://api.anthropic.com/v1 USAGE_LOG=usage.jsonl \
        python3 usage_proxy.py 8787
"""
import json, os, sys, time, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = os.environ["UPSTREAM_BASE_URL"].rstrip("/")
LOG = os.environ["USAGE_LOG"]
lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        path = self.path[len("/v1"):] if self.path.startswith("/v1") else self.path
        headers = {k: v for k, v in self.headers.items() if k.lower() in ("authorization", "content-type", "x-api-key", "anthropic-version")}
        req = urllib.request.Request(UPSTREAM + path, data=body, headers=headers, method="POST")
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                status, data = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, data = e.code, e.read()
        except Exception as e:  # network failure: report as 502 like a gateway would
            status, data = 502, json.dumps({"error": str(e)}).encode()
        usage = None
        try:
            usage = json.loads(data).get("usage")
        except Exception:
            pass
        with lock, open(LOG, "a") as f:
            f.write(json.dumps({"t": round(t0, 3), "seconds": round(time.time() - t0, 2),
                                "status": status, "usage": usage}) + "\n")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
