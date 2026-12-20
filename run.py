#!/usr/bin/env python3
"""Run the local demo HTTP server; no production deployment claim."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from app.api import Application, ROOT
from app.errors import DomainError

MAX_BODY = 1_000_000


class Handler(BaseHTTPRequestHandler):
    app = None
    server_version = "RegionalIndustryDemo/1.0"

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def _dispatch(self, method):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            payload = {}
            if method == "POST":
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length > MAX_BODY:
                        raise DomainError("request body too large", 413)
                    payload = json.loads(self.rfile.read(length) or b"{}")
                    if not isinstance(payload, dict):
                        raise DomainError("JSON body must be an object", 400)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    self._json(400, {"error": "invalid JSON"})
                    return
                except DomainError as exc:
                    self._json(exc.status, {"error": exc.message})
                    return
            query = {key: values[-1] for key, values in parse_qs(parsed.query).items()}
            status, body = self.app.handle(method, parsed.path, payload, query)
            self._json(status, body)
            return
        if method != "GET":
            self._json(405, {"error": "method not allowed"})
            return
        self._static(parsed.path)

    def _json(self, status, body):
        raw = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _static(self, url_path):
        relative = unquote(url_path).lstrip("/") or "web/index.html"
        if relative == "app.js" or relative == "styles.css":
            relative = "web/" + relative
        candidate = (ROOT / relative).resolve()
        if ROOT.resolve() not in candidate.parents or not candidate.is_file():
            self._json(404, {"error": "static file not found"})
            return
        raw = candidate.read_bytes()
        content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type in {"application/javascript", "image/svg+xml"}:
            content_type += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self'")
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}")


def main():
    parser = argparse.ArgumentParser(description="Regional industry AI synthetic vertical slice")
    parser.add_argument("--host", default="127.0.0.1", help="Use 0.0.0.0 only on a trusted demo network")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    Handler.app = Application()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Synthetic demo at http://{args.host}:{args.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
