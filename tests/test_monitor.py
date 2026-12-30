import json
import threading
from http.client import HTTPConnection
from unittest.mock import patch

import pytest

from live.__main__ import Monitor, create, bank


def row(identifier, timestamp=100):
    return dict(
        id=identifier, merchant="Market", currency="GBP", amount=30, timestamp=timestamp
    )


def test_consent_and_clear():
    monitor = Monitor()
    with (
        patch.object(bank, "configured", return_value=False),
        patch.object(bank, "fetch") as fetch,
    ):
        with pytest.raises(ValueError):
            monitor.toggle(True)
        monitor.poll()
        fetch.assert_not_called()
    with (
        patch.object(bank, "configured", return_value=True),
        patch.object(
            bank, "fetch", return_value=[row("a"), row("b", 101), row("a")]
        ) as fetch,
    ):
        monitor.toggle(True)
        monitor.poll()
        monitor.poll()
        fetch.assert_called_once()
        items = monitor.snapshot()["items"]
        assert len(items) == 2 and items[0]["score"] >= 60
        assert monitor.action("/review", {"id": "b"})["items"][0]["reviewed"]
        monitor.toggle(False)
        assert not monitor.snapshot()["items"] and not monitor.rows
        assert not monitor.reviewed


def test_stop_while_syncing():
    monitor = Monitor()

    def fetch():
        monitor.toggle(False)
        return [row("a")]

    with (
        patch.object(bank, "configured", return_value=True),
        patch.object(bank, "fetch", fetch),
    ):
        monitor.toggle(True)
        monitor.poll()
        assert not monitor.rows and not monitor.last_sync


def test_stale_snapshot_and_backoff():
    monitor = Monitor()
    with (
        patch.object(bank, "configured", return_value=True),
        patch.object(
            bank, "fetch", side_effect=[[row("a")], bank.BankError("sensitive", 300)]
        ),
    ):
        monitor.toggle(True)
        monitor.poll()
        monitor.next_poll = 0
        monitor.poll()
        data = monitor.snapshot()
        assert data["error"] and "sensitive" not in data["error"]
        assert data["wait"] >= 299 and data["items"]


def test_http_auth_and_checks():
    with create() as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def post(path, data, **overrides):
            c = HTTPConnection(server.host, timeout=3)
            headers = {
                "Origin": "http://" + server.host,
                "Authorization": "Bearer " + server.token,
                "Content-Type": "application/json",
                **overrides,
            }
            c.request("POST", path, json.dumps(data), headers)
            response = c.getresponse()
            return response.status, response.read()

        try:
            assert post("/start", {}, Origin="https://example.org")[0] == 403
            assert post("/status", {}, Authorization="")[0] == 403
            assert post("/status", {}, Host="example.org")[0] == 403
            assert post("/check", {"message": "X" * 3001})[0] == 400
            status, text = post(
                "/check", {"message": "Please send your OTP to Person A"}
            )
            assert (
                status == 200
                and json.loads(text)["score"] >= 60
                and b"Person A" not in text
            )
            assert (
                post("/payment", dict(merchant="M", currency="GBP", amount="nan"))[0]
                == 400
            )
            status, text = post(
                "/payment", dict(merchant="M", currency="INR", amount="200000")
            )
            assert status == 200 and json.loads(text)["score"] >= 30
            assert not server.monitor.rows
        finally:
            server.shutdown()
            thread.join()
