import json
import secrets
import threading
import time
from http.client import HTTPConnection

import pytest
from live.__main__ import Monitor, create


@pytest.fixture
def key(monkeypatch):
    token = secrets.token_urlsafe(32)
    monkeypatch.setenv("PAUSE_FEED_KEY", token)
    monkeypatch.setenv("PAUSE_FEED_SCOPE", "scope_TEST")
    monkeypatch.setenv("PAUSE_FEED_UNTIL", str(int(time.time()) + 1800))
    return "Bearer " + token


def debit(**overrides):
    row = dict(
        scope="scope_TEST",
        id="event_001",
        timestamp=int(time.time()) - 10,
        amount_paise=120000,
        currency="INR",
        merchant="Book shop",
        type="posted_debit",
    )
    return {**row, **overrides}


def test_default_off(monkeypatch):
    for k in ("KEY", "SCOPE", "UNTIL"):
        monkeypatch.delenv("PAUSE_FEED_" + k, raising=False)
    m = Monitor()
    assert not m.snapshot()["feed"]["available"]
    with pytest.raises(ValueError):
        m.action("/enable-feed", dict(consent=True))
    monkeypatch.setenv("PAUSE_FEED_KEY", "invalid")
    with pytest.raises(ValueError):
        Monitor()


def test_http_consent_and_revocation(key):
    with create() as s:
        thread = threading.Thread(target=s.serve_forever, daemon=True)
        thread.start()

        def send(event, auth=key, path="/partner/debit", browser=False):
            c = HTTPConnection(s.host, timeout=3)
            headers = {"Authorization": auth, "Content-Type": "application/json"}
            if browser:
                headers["Origin"] = "http://" + s.host
            c.request("POST", path, json.dumps(event), headers)
            response = c.getresponse()
            return response.status, response.read()

        try:
            event = debit()
            admin = "Bearer " + s.token
            assert send(event)[0] == 403
            assert send({}, path="/status", browser=True)[0] == 403
            assert send({"consent": False}, admin, "/enable-feed", True)[0] == 400
            assert send({"consent": True}, admin, "/enable-feed", True)[0] == 200
            assert send(event, browser=True)[0] == 403
            assert send(event, admin)[0] == 403
            assert send(event) == (200, b'{"status": "accepted"}')
            assert send(event) == (200, b'{"status": "duplicate"}')
            assert send({**event, "amount_paise": 1})[0] == 400
            assert send(dict(scope="scope_TEST", type="revoked"))[0] == 200
            assert not s.monitor.indian
            assert send(event)[0] == 403
            assert send({}, admin, "/quit", True)[0] == 200
            assert send({}, admin, "/status", True)[0] == 403
        finally:
            s.shutdown()
            thread.join()


@pytest.mark.parametrize(
    "bad",
    [
        {"timestamp": 0},
        {"amount_paise": -1},
        {"amount_paise": True},
        {"currency": "USD"},
        {"type": "credit"},
        {"merchant": "1234567890"},
        {"extra": "data"},
        {"scope": "other_scope"},
        {"merchant": "abc@upi"},
        {"id": "x"},
    ],
)
def test_bad_events(key, bad):
    monitor = Monitor()
    monitor.action("/enable-feed", {"consent": True})
    with pytest.raises((ValueError, PermissionError)):
        monitor.receive(key, debit(**bad))
    assert not monitor.indian


def test_late_posting_and_expiry(key):
    m = Monitor()
    m.action("/enable-feed", dict(consent=True))
    event = debit()
    m.receive(key, event)
    m.action("/review", dict(id="feed-event_001"))
    m.receive(key, debit(id="event_002", timestamp=event["timestamp"] - 40))
    newest = m.snapshot()["indian"][0]
    assert newest["score"] >= 60 and not newest["reviewed"]
    with pytest.raises(ValueError):
        m.action("/import", {"csv": "Date,Debit,Description\n01/01/2026,250,Test"})
    m.feed.until = 0
    assert not m.snapshot()["indian"]
    assert not m.feed.active and not m.indian_reviews
