#!/usr/bin/env python3
"""A pass-through relay between the harness and the model endpoint that records
token usage per request. The harness is unchanged: point TAH_BASE_URL at
http://127.0.0.1:<port>/v1. The API key passes through in the request header and
is never logged.

Usage: usage_relay.py <port> <upstream base, e.g. https://api.anthropic.com/v1> <log.jsonl>
The current case id is read from <log.jsonl>.case (written by the replay driver).
"""
import json, sys, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, UPSTREAM, LOG = int(sys.argv[1]), sys.argv[2].rstrip("/"), sys.argv[3]


class Relay(BaseHTTPRequestHandler):
    # HTTP/1.1 keep-alive. With the default (HTTP/1.0, close after each reply) the
    # harness's HttpClient sometimes reuses a connection the relay has already closed,
    # and the call fails on the relay hop ("An error occurred while sending the request").
    protocol_version = "HTTP/1.1"
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        path = self.path[3:] if self.path.startswith("/v1") else self.path
        headers = {k: v for k, v in self.headers.items() if k.lower() in ("authorization", "content-type", "api-key", "x-api-key")}
        req = urllib.request.Request(UPSTREAM + path, data=body, headers=headers, method="POST")
        t0 = time.time()
        retries = 0
        while True:
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    status, data = r.status, r.read()
                break
            except urllib.error.HTTPError as e:
                status, data = e.code, e.read()
                break
            except Exception as e:  # connection-level failure on the relay's own hop: retry, and record it
                retries += 1
                if retries > 3:
                    status, data = 502, json.dumps({"error": {"message": f"relay: {e}"}}).encode()
                    break
                time.sleep(2 * retries)
        try:
            case = open(LOG + ".case").read().strip()
        except OSError:
            case = ""
        usage = {}
        try:
            usage = json.loads(data).get("usage") or {}
        except Exception:
            pass
        with open(LOG, "a") as f:
            f.write(json.dumps({"case": case, "status": status, "seconds": round(time.time() - t0, 2), "relayRetries": retries,
                                "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens")}) + "\n")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), Relay).serve_forever()
