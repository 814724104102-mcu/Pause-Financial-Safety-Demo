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
from .partner import Feed
from .sandbox import Sandbox


class Monitor:
    def __init__(self):
        self.lock = threading.Lock()
        self.feed = Feed()
        self.version = 0
        self.closed = False
        self.sandbox = Sandbox()
        self.delivery = 0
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

    def close(self):
        with self.lock:
            self.closed = True
            self.sandbox.revoke()
            self.generation += 1
            self.enabled = False
            self.rows.clear()
            self.reports.clear()
            self.reviewed.clear()
            self.feed.revoke()
            self.clear_india()

    def clear_india(self):
        self.version += 1
        self.indian.clear()
        self.indian_reviews.clear()
        self.imported = 0

    def expire(self):
        if self.feed.active and not self.feed.available():
            self.feed.revoke()
            self.clear_india()

    def receive(self, auth, event):
        with self.lock:
            self.expire()
            if not self.feed.authorized(auth) or event.get("scope") != self.feed.scope:
                raise PermissionError
            if event.get("type") == "revoked" and set(event) == {"type", "scope"}:
                if self.feed.active:
                    self.clear_india()
                self.feed.revoke()
                return "revoked"
            return self.feed.accept(event, self.indian, self.indian_reviews)

    def toggle(self, enabled):
        with self.lock:
            if self.closed or (enabled and not bank.configured()):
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

    def sweep(self):
        while not self.closed:
            with self.lock:
                self.expire()
                self.sandbox.tick()
            time.sleep(0.25)

    def run(self):
        while not self.closed:
            self.poll()
            time.sleep(1)

    def snapshot(self):
        with self.lock:
            self.expire()
            return dict(
                feed=dict(
                    available=self.feed.available(),
                    active=self.feed.active,
                    until=self.feed.until,
                    received=self.feed.received,
                    revoked=self.feed.revoked,
                ),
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

    def envelope(self, state):
        # Allocate under the monitor lock so late HTTP replies cannot undo
        # newer stream updates, including consent revocations.
        self.delivery += 1
        return dict(state, sequence=self.delivery)

    def action(self, path, data):
        if path.startswith("/sandbox/"):
            with self.lock:
                if self.closed:
                    raise ValueError
                return self.envelope(self.sandbox.action(path, data))
        if path in ("/upi", "/link"):
            values = [data.get(k, "") for k in ("text", "name", "amount")]
            if not all(isinstance(v, str) and len(v) <= 3000 for v in values):
                raise ValueError
            return (
                india.inspect_upi(*values)
                if path == "/upi"
                else india.inspect_link(values[0])
            )
        if path == "/enable-feed":
            with self.lock:
                if (
                    not self.feed.available()
                    or self.feed.active
                    or self.imported
                    or data.get("consent") is not True
                ):
                    raise ValueError
                self.version += 1
                self.feed.active = True
            return self.snapshot()
        if path == "/import":
            with self.lock:
                if self.feed.active:
                    raise ValueError
                version = self.version
            history = []
            for row in statements.parse_csv(data["csv"]):
                history.append({**row, **risk.assess(row, history)})
            with self.lock:
                if self.closed or version != self.version or self.feed.active:
                    raise ValueError
                self.version += 1
                self.indian = history
                self.imported = int(time.time())
                self.indian_reviews.clear()
            return self.snapshot()
        if path == "/forget":
            with self.lock:
                if self.feed.active:
                    self.feed.revoke()
                self.clear_india()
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
                self.expire()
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


class LocalServer(ThreadingHTTPServer):
    # Limit concurrent loopback connections and fail closed on expiry.
    def process_request(self, request, address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()

    def service_actions(self):
        if time.monotonic() >= self.deadline and not self.monitor.closed:
            self.monitor.close()

    def server_close(self):
        if hasattr(self, "monitor"):
            self.monitor.close()
        super().server_close()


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
        self.send_header(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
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
            "/sandbox.css": ("sandbox.css", "text/css"),
            "/sandbox.js": ("sandbox.js", "text/javascript; charset=utf-8"),
            "/stream.js": ("stream.js", "text/javascript; charset=utf-8"),
            "/ui.css": ("ui.css", "text/css"),
        }
        if self.headers.get("Host") != self.server.host or self.path not in files:
            return self.reply(404)
        name, mime = files[self.path]
        self.reply(200, Path(__file__).with_name(name).read_bytes(), mime)

    def partner_event(self):
        auth = self.headers.get("Authorization", "")
        monitor = self.server.monitor
        if (
            self.headers.get("Host") != self.server.host
            or "Origin" in self.headers
            or not monitor.feed.authorized(auth)
        ):
            return self.reply(403)
        try:
            length = int(self.headers["Content-Length"])
            if (
                not 0 < length <= 2048
                or self.headers.get_content_type() != "application/json"
            ):
                raise ValueError

            def unique(pairs):
                result = dict(pairs)
                if len(result) != len(pairs):
                    raise ValueError
                return result

            event = json.loads(self.rfile.read(length), object_pairs_hook=unique)
            if not isinstance(event, dict):
                raise ValueError
            status = monitor.receive(auth, event)
        except PermissionError:
            return self.reply(403)
        except OverflowError:
            return self.reply(409)
        except (ValueError, TypeError, RecursionError):
            return self.reply(400)
        return self.reply(200, json.dumps({"status": status}).encode())

    def sandbox_stream(self):
        if not self.server.stream_slots.acquire(blocking=False):
            return self.reply(429)
        try:
            self.close_connection = True
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Connection", "close")
            self.end_headers()
            monitor = self.server.monitor
            end = min(self.server.deadline, time.monotonic() + 45)
            last = None
            heartbeat = 0
            while time.monotonic() < end:
                with monitor.lock:
                    if monitor.closed:
                        return
                    state = monitor.sandbox.snapshot()
                    if state != last:
                        message = monitor.envelope(state)
                if state != last:
                    self.wfile.write(json.dumps(message).encode() + b"\n")
                    last = state
                    heartbeat = time.monotonic() + 3
                elif time.monotonic() >= heartbeat:
                    self.wfile.write(b"\n")
                    heartbeat = time.monotonic() + 3
                time.sleep(0.25)
        except OSError:
            pass  # Client disconnected or timed out.
        finally:
            self.server.stream_slots.release()

    def do_POST(self):
        if self.server.monitor.closed or time.monotonic() >= self.server.deadline:
            return self.reply(403)
        if self.path == "/partner/debit":
            return self.partner_event()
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
                if self.server.monitor.closed:
                    return self.reply(403)
                return self.reply(200, json.dumps({"text": text}).encode())
            if (
                not 0 < size <= (3000000 if self.path == "/import" else 25000)
                or self.headers.get_content_type() != "application/json"
            ):
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
            if self.path == "/sandbox/stream":
                return self.sandbox_stream()
            if self.path == "/quit":
                self.server.monitor.close()
                return self.reply(200, b'{"closed":true}')
            result = self.server.monitor.action(self.path, data)
            output = json.dumps(result, allow_nan=False).encode()
        except (KeyError, ValueError, TypeError, RecursionError):
            return self.reply(400)
        self.reply(200, output)


def create(port=0):
    monitor = Monitor()
    server = LocalServer(("127.0.0.1", port), Handler)
    server.host = f"127.0.0.1:{server.server_port}"
    server.token = secrets.token_urlsafe(32)
    server.monitor = monitor
    server.stream_slots = threading.BoundedSemaphore(5)
    server.slots = threading.BoundedSemaphore(24)
    server.deadline = time.monotonic() + 8 * 3600
    return server


if __name__ == "__main__":
    from .access import unlock

    unlock()
    with create(int(os.getenv("PAUSE_PORT", "8765"))) as server:
        threading.Thread(target=server.monitor.sweep, daemon=True).start()
        threading.Thread(target=server.monitor.run, daemon=True).start()
        print(
            f"Open this private URL on this computer: http://{server.host}/#{server.token}",
            flush=True,
        )
        try:
            server.timeout = 0.5
            while not server.monitor.closed:
                server.handle_request()
                server.service_actions()
        except KeyboardInterrupt:
            pass
