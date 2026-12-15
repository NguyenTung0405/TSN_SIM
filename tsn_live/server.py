"""Local web server for the TSN live demo (standard library only).

    python -B -m tsn_live.server            # http://127.0.0.1:8765/
    python -B -m tsn_live.server --check    # self-test, then exit

Binds to 127.0.0.1 only. Serves tsn_live/web/ statically and one JSON API:
    GET /api/meta
    GET /api/solve?scenario=E1|E2&capacity=4..22&alpha=1&beta=1
Every /api/solve response is recomputed by the verified tsn_sim engine
(or served from an in-process cache of an identical earlier request).
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import socket
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import engine

WEB = (Path(__file__).parent / "web").resolve()
_LOCK = threading.Lock()


def _number(text, name):
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise ValueError(name + " must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + " must be finite")
    return int(value) if value.is_integer() else value


def api_meta():
    lo, hi = engine.CAPACITY_RANGE
    return {"mode": engine.MODE, "research_status": engine.STATUS,
            "scenarios": {"E1": "Cầu cân bằng", "E2": "Cầu lệch về G1–G3"},
            "capacity": {"min": lo, "max": hi, "default": engine.BASE_CAPACITY, "normal": 23},
            "beta_presets": [1, 100, 300, 1000],
            "methods": engine.METHOD_ORDER, "method_label": engine.METHOD_LABEL,
            "code_sha256": engine.code_sha256()}


def api_solve(query):
    allowed = {"scenario", "capacity", "alpha", "beta"}
    extra = set(query) - allowed
    if extra:
        raise ValueError("unknown parameter: " + ", ".join(sorted(extra)))
    one = lambda k, d: query[k][0] if k in query else d
    with _LOCK:
        return engine.solve(one("scenario", "E1"),
                            _number(one("capacity", engine.BASE_CAPACITY), "capacity"),
                            _number(one("alpha", 1), "alpha"),
                            _number(one("beta", 1), "beta"))


class Handler(BaseHTTPRequestHandler):
    server_version = "TSNLive/1"

    def log_message(self, fmt, *args):
        sys.stderr.write("[tsn_live] " + fmt % args + "\n")

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, value):
        self._send(code, json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def do_GET(self):
        url = urlparse(self.path)
        try:
            if url.path == "/api/meta":
                return self._json(200, api_meta())
            if url.path == "/api/solve":
                return self._json(200, api_solve(parse_qs(url.query)))
            if url.path.startswith("/api/"):
                return self._json(404, {"error": "unknown endpoint"})
            rel = "index.html" if url.path in ("", "/") else url.path.lstrip("/")
            target = (WEB / rel).resolve()
            if not target.is_relative_to(WEB) or not target.is_file():
                return self._json(404, {"error": "not found"})
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                ctype += "; charset=utf-8"
            return self._send(200, target.read_bytes(), ctype)
        except ValueError as exc:
            return self._json(400, {"error": str(exc)})
        except Exception as exc:  # never leak a traceback to the page
            sys.stderr.write("[tsn_live] internal error: %r\n" % (exc,))
            return self._json(500, {"error": "internal error"})

    do_HEAD = do_GET


class ExclusiveServer(ThreadingHTTPServer):
    """Refuse a port that is already in use. On Windows Python's default (SO_REUSEADDR) lets a second
    server bind the same port silently, so an old window keeps answering and the new one is never reached."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):       # Windows only
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def make_server(port=8765, tries=1):
    """Bind 127.0.0.1:port; on a busy port try the next ones (tries > 1)."""
    last = None
    for p in range(port, port + tries):
        try:
            return ExclusiveServer(("127.0.0.1", p), Handler)
        except OSError as exc:
            last = exc
    raise last


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--open", action="store_true", help="open the page in the default browser")
    p.add_argument("--check", action="store_true")
    args = p.parse_args(argv)
    if args.check:
        r = engine.solve("E1", engine.BASE_CAPACITY, 1, 1)
        print(json.dumps({"ok": True, "mode": r["mode"], "timing_ms": r["timing_ms"],
                          "EMIT_J": r["methods"][engine.EMIT]["metrics"]["J"]}))
        return 0
    engine._static("E1"); engine._static("E2")   # fail fast on hash drift
    srv = make_server(args.port, tries=10)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"TSN live demo: {url}   (Ctrl+C to stop)", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
