"""Single-user loopback application. No telemetry or request logging."""

import json
import math
import os
import re
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import bank, risk, india, media, statements


class Monitor:
    def __init__(self):
        self.lock = threading.Lock()
        self.enabled = False
        self.generation = 0
        self.next_poll = 0
        self.last_sync = 0
        self.error = ""
        self.rows = []
        self.reports = []
        self.reviewed = set()
        self.indian = []
        self.imported = 0
        self.indian_reviews = set()

    def toggle(self, enabled):
        with self.lock:
            if enabled and not bank.configured():
                raise ValueError
            if self.enabled != enabled:
                self.generation += 1
            self.enabled = enabled
            if not enabled:
                self.rows.clear()
                self.reports.clear()
                self.reviewed.clear()
                self.last_sync = 0
                self.error = ""

    def poll(self):
        with self.lock:
            if not self.enabled or time.time() < self.next_poll:
                return
            generation = self.generation
            self.next_poll = time.time() + 60
        try:
            rows = bank.fetch()
            seen = set()
            history, reports = [], []
            for row in sorted(rows, key=lambda r: r["timestamp"]):
                if row["id"] in seen:
                    continue
                seen.add(row["id"])
                result = risk.assess(row, history)
                history.append(row)
                reports.append({**row, **result})
        except Exception as exc:
            with self.lock:
                if generation == self.generation:
                    self.error = "Sync failed. Check bank access and connectivity."
                    delay = exc.retry_after if isinstance(exc, bank.BankError) else 60
                    self.next_poll = time.time() + max(60, delay or 60)
            return
        with self.lock:
            if generation == self.generation:
                self.rows = history
                self.reports = reports[::-1]
                self.reviewed.intersection_update(seen)
                self.last_sync = int(time.time())
                self.error = ""

    def run(self):
        while True:
            self.poll()
            time.sleep(1)

    def snapshot(self):
        with self.lock:
            return dict(
                configured=bank.configured(),
                enabled=self.enabled,
                last=self.last_sync,
                error=self.error,
                wait=max(0, math.ceil(self.next_poll - time.time())),
                imported=self.imported,
                indian=[
                    dict(r, reviewed=r["id"] in self.indian_reviews)
                    for r in reversed(self.indian)
                ],
                items=[
                    dict(r, reviewed=r["id"] in self.reviewed) for r in self.reports
                ],
            )

    def action(self, path, data):
        if path in ("/upi", "/link"):
            values = [data.get(k, "") for k in ("text", "name", "amount")]
            if not all(isinstance(v, str) and len(v) <= 3000 for v in values):
                raise ValueError
            return (
                india.inspect_upi(*values)
                if path == "/upi"
                else india.inspect_link(values[0])
            )
        if path == "/import":
            history = []
            for row in statements.parse_csv(data["csv"]):
                history.append({**row, **risk.assess(row, history)})
            with self.lock:
                self.indian = history
                self.imported = int(time.time())
                self.indian_reviews.clear()
            return self.snapshot()
        if path == "/forget":
            with self.lock:
                self.indian = []
                self.imported = 0
                self.indian_reviews.clear()
            return self.snapshot()
        if path == "/check":
            message = data.get("message", "")
            if not isinstance(message, str) or len(message) > 3000:
                raise ValueError
            return india.analyze(message)
        if path == "/payment":
            merchant = data["merchant"]
            currency = data["currency"]
            raw = data["amount"]
            if not (
                isinstance(merchant, str)
                and 0 < len(merchant.strip()) <= 100
                and currency in ("INR", "GBP", "USD", "EUR")
                and isinstance(raw, str)
                and re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,2})?", raw)
                and float(raw) > 0
            ):
                raise ValueError
            row = dict(
                merchant=merchant.strip(),
                currency=currency,
                amount=float(raw),
                timestamp=int(time.time()),
                id=secrets.token_hex(12),
            )
            with self.lock:
                return risk.assess(row, self.indian if currency == "INR" else self.rows)
        if path == "/review":
            with self.lock:
                key = data["id"]
                if any(row["id"] == key for row in self.indian):
                    self.indian_reviews.add(key)
                elif any(row["id"] == key for row in self.rows):
                    self.reviewed.add(key)
                else:
                    raise ValueError
        elif path == "/start":
            self.toggle(True)
        elif path == "/stop":
            self.toggle(False)
        elif path != "/status":
            raise ValueError
        return self.snapshot()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(8)

    def reply(self, status, body=b"", mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        files = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/tools.js": ("tools.js", "text/javascript; charset=utf-8"),
            "/ui.js": ("ui.js", "text/javascript; charset=utf-8"),
            "/ui.css": ("ui.css", "text/css"),
        }
        if self.headers.get("Host") != self.server.host or self.path not in files:
            return self.reply(404)
        name, mime = files[self.path]
        self.reply(200, Path(__file__).with_name(name).read_bytes(), mime)

    def do_POST(self):
        if (
            self.headers.get("Host") != self.server.host
            or self.headers.get("Origin") != "http://" + self.server.host
            or not secrets.compare_digest(
                self.headers.get("Authorization", "").encode(),
                ("Bearer " + self.server.token).encode(),
            )
        ):
            return self.reply(403)
        try:
            size = int(self.headers["Content-Length"])
            if self.path in ("/qr", "/ocr", "/voice"):
                if (
                    not 0 < size <= 6_000_000
                    or self.headers.get_content_type() != "application/octet-stream"
                ):
                    raise ValueError
                try:
                    text = media.extract(
                        self.path[1:],
                        self.rfile.read(size),
                        self.headers.get("X-Language", "en"),
                    )
                except ValueError as exc:
                    return self.reply(422, json.dumps({"error": str(exc)}).encode())
                except Exception:
                    return self.reply(422, b'{"error":"Unable to decode this media."}')
                return self.reply(200, json.dumps({"text": text}).encode())
            if (
                not 0 < size <= (3000000 if self.path == "/import" else 25000)
                or self.headers.get_content_type() != "application/json"
            ):
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
            result = self.server.monitor.action(self.path, data)
            output = json.dumps(result, allow_nan=False).encode()
        except (KeyError, ValueError, TypeError, RecursionError):
            return self.reply(400)
        self.reply(200, output)


def create(port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.host = f"127.0.0.1:{server.server_port}"
    server.token = secrets.token_urlsafe(32)
    server.monitor = Monitor()
    return server


if __name__ == "__main__":
    from .access import unlock

    unlock()
    with create(int(os.getenv("PAUSE_PORT", "8765"))) as server:
        threading.Thread(target=server.monitor.run, daemon=True).start()
        print(
            f"Open this private URL on this computer: http://{server.host}/#{server.token}",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
