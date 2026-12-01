"""Fake CRM endpoint for local development.

Accepts POST /api/leads and responds like the dealer CRM does, including
its typical response latency.
"""
import json
import os
import random
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("CRM_STUB_PORT", "8081"))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"status": "ok"})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            json.loads(raw)
        except ValueError:
            return self._send(400, {"error": "invalid json"})

        time.sleep(random.uniform(0.4, 1.5))
        self._send(201, {"reference": "CRM-" + uuid.uuid4().hex[:10].upper(), "status": "queued"})

    def log_message(self, fmt, *args):
        print("[crm-stub] " + fmt % args, flush=True)


if __name__ == "__main__":
    print(f"CRM stub listening on :{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
