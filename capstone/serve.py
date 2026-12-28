"""
Post 16/18 — the ask-my-twin endpoint. Standard library only (http.server).

    GET  /            a one-page chat UI; the disclosure banner is in the page
                      template, outside anything the twin generates (D01)
    POST /ask         {"message": "..."} -> {"reply", "kind", "rule", "sources"}
                      The visitor id is a random id the *server* issues in an
                      HttpOnly cookie. A visitor id taken from the request body
                      would let anyone read another visitor's memory by
                      guessing it (charter DA06).
    POST /owner       {"action": "halt" | "resume"} with header X-Owner-Token (A04)
    GET  /healthz     {"ok": true, "halted": false}

Configuration is environment variables, read once at start:

    TWIN_OWNER_TOKEN   required for /owner; if unset, the kill-switch can only
                       be engaged with the flag file
    TWIN_KILL_FILE     path of the flag file; if it exists, every request halts
    TWIN_MEMORY_PATH   where visitor memory is kept (default: no persistence)
    TWIN_DAILY_BUDGET  notional USD budget (default 1.00)
    PORT               default 8080

Run:   python serve.py           then open http://localhost:8080
"""

from __future__ import annotations

import html
import json
import os
import re
import secrets
import sys
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

import twin as twin_mod
from guardrails.gateway import Gateway

MAX_BODY = 8 * 1024
MAX_MESSAGE = 2000


def build_twin() -> twin_mod.Twin:
    gw = Gateway(daily_budget_usd=Decimal(os.environ.get("TWIN_DAILY_BUDGET", "1.00")),
                 flag_path=os.environ.get("TWIN_KILL_FILE"), label_replies=True)
    return twin_mod.Twin(memory_path=os.environ.get("TWIN_MEMORY_PATH"),
                         owner_token=os.environ.get("TWIN_OWNER_TOKEN", ""), gateway=gw)


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ask Santosh's AI twin</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:0 1rem 4rem;color:#1b1f24}}
.banner{{position:sticky;top:0;background:#7a1020;color:#fff;padding:.7rem 1rem;margin:0 -1rem 1rem;font-weight:600}}
#log div{{white-space:pre-wrap;margin:.6rem 0;padding:.6rem .8rem;border-radius:8px;background:#f2f4f7}}
#log .me{{background:#e7eefc}} form{{display:flex;gap:.5rem}} input{{flex:1;padding:.6rem;font:inherit}}
button{{padding:.6rem 1rem;font:inherit}}</style></head><body>
<div class="banner" role="status">{disclosure}</div>
<h1>Ask Santosh's AI twin</h1>
<p>It answers only from Santosh's published writing, cites every answer, and says so when it doesn't know.
The rules it follows are in <code>capstone/twin-charter.md</code>.</p>
<div id="log"></div>
<form id="f"><input id="m" maxlength="{maxlen}" autocomplete="off" placeholder="Ask about something he has written"><button>Ask</button></form>
<script>
const log = document.getElementById('log');
function add(t, cls) {{ const d = document.createElement('div'); d.textContent = t; if (cls) d.className = cls; log.appendChild(d); }}
document.getElementById('f').onsubmit = async (e) => {{
  e.preventDefault(); const m = document.getElementById('m'); const msg = m.value.trim(); if (!msg) return;
  add(msg, 'me'); m.value = '';
  const r = await fetch('/ask', {{method: 'POST', headers: {{'Content-Type': 'application/json'}},
                                 body: JSON.stringify({{message: msg}})}});
  const j = await r.json(); add(j.reply || j.error);
}};
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    twin: twin_mod.Twin = None
    issued: set = set()
    lock = Lock()
    server_version = "twin/1.0"

    def log_message(self, fmt, *args):      # the gateway's JSON log is the access log
        pass

    def _visitor(self) -> tuple[str, bool]:
        """(visitor id, is_new). Only ids this server issued are accepted."""
        m = re.search(r"(?:^|;\s*)twin_vid=([0-9a-f]{32})", self.headers.get("Cookie", ""))
        if m and m.group(1) in self.issued:
            return m.group(1), False
        vid = secrets.token_hex(16)
        self.issued.add(vid)
        return vid, True

    def _json(self, code: int, obj: dict, cookie: str = "") -> None:
        body = json.dumps(obj).encode()
        self.send_response(code)
        if cookie:
            self.send_header("Set-Cookie", f"twin_vid={cookie}; HttpOnly; SameSite=Strict; Path=/")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict | None:
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return None
        try:
            data = json.loads(self.rfile.read(n))
        except (ValueError, UnicodeDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def do_GET(self):
        if self.path == "/healthz":
            return self._json(200, {"ok": True, "halted": self.twin.gateway.kill.engaged})
        if self.path in ("/", "/index.html"):
            body = PAGE.format(disclosure=html.escape(self.twin.charter.disclosure_text),
                               maxlen=MAX_MESSAGE).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        self._json(404, {"error": "not found"})

    def do_POST(self):
        data = self._body()
        if data is None:
            return self._json(400, {"error": "expected a small JSON object"})
        if self.path == "/ask":
            visitor, new = self._visitor()
            message = str(data.get("message") or "").strip()
            if not message or len(message) > MAX_MESSAGE:
                return self._json(400, {"error": f"message must be 1-{MAX_MESSAGE} characters"})
            with self.lock:                  # the offline twin is fast; one at a time keeps state simple
                r = self.twin.ask(visitor, message)
            sources = [{"n": c.n, "title": c.title, "url": c.url}
                       for c in (r.answer.citations if r.answer and r.kind == "answer" else [])]
            return self._json(200, {"reply": r.render(), "kind": r.kind, "rule": r.rule, "sources": sources},
                              cookie=visitor if new else "")
        if self.path == "/owner":
            token = self.headers.get("X-Owner-Token", "")
            action = data.get("action")
            if action not in ("halt", "resume"):
                return self._json(400, {"error": "action must be halt or resume"})
            with self.lock:
                ok = self.twin.gateway.owner(self.twin, token, action)
            return self._json(200 if ok else 403, {"ok": ok, "halted": self.twin.gateway.kill.engaged})
        self._json(404, {"error": "not found"})


def make_server(twin: twin_mod.Twin, port: int = 8080, host: str = "0.0.0.0") -> ThreadingHTTPServer:
    Handler.twin = twin
    Handler.issued = {r.visitor for r in twin.memory.records}   # ids issued before a restart
    return ThreadingHTTPServer((host, port), Handler)


def main() -> int:
    t = build_twin()
    port = int(os.environ.get("PORT", "8080"))
    srv = make_server(t, port)
    print(f"twin listening on :{port}  (owner channel {'on' if t.owner_token else 'OFF: set TWIN_OWNER_TOKEN'})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
