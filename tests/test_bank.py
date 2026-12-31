"""Transport fixtures only. No real bank credentials or network access."""

import json
from datetime import datetime, timezone
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import pytest

from live import bank


NOW = datetime(2026, 1, 3, tzinfo=timezone.utc).timestamp()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("MONZO_ACCESS_TOKEN", "fake-secret")
    monkeypatch.setenv("MONZO_ACCOUNT_ID", "acc_demo")
    monkeypatch.setattr(bank.time, "time", lambda: NOW)
    transport = Mock()
    monkeypatch.setattr(bank, "HTTPSConnection", transport)
    return transport


def reply(rows=(), status=200):
    result = Mock(status=status)
    result.read.return_value = json.dumps({"transactions": rows}).encode()
    return result


def debit(**changes):
    return {
        "id": "tx_demo",
        "created": "2026-01-02T23:00:00Z",
        "amount": -1250,
        "currency": "GBP",
        "merchant": {"name": "Shop"},
        **changes,
    }


def test_disabled_without_consent(client, monkeypatch):
    monkeypatch.delenv("MONZO_ACCESS_TOKEN")
    assert not bank.configured()
    with pytest.raises(bank.BankError):
        bank.fetch()
    client.assert_not_called()


def test_read_only_and_filtered(client):
    client.return_value.getresponse.return_value = reply(
        [
            debit(),
            debit(
                id="tx_old",
                created="2026-01-02T01:00:00+01:00",
                merchant=None,
                amount=-1,
                description="  Rail   travel ",
            ),
            debit(amount=123),
            debit(amount=0),
            debit(decline_reason="declined"),
            debit(created="2026-01-01T22:00:00Z"),
            debit(created="2026-01-04T00:00:00Z"),
        ]
    )
    assert bank.configured()
    assert bank.fetch() == [
        dict(
            id="tx_old",
            amount=0.01,
            currency="GBP",
            merchant="Rail travel",
            timestamp=NOW - 86400,
        ),
        dict(
            id="tx_demo",
            amount=12.5,
            currency="GBP",
            merchant="Shop",
            timestamp=NOW - 3600,
        ),
    ]
    client.assert_called_once_with("api.monzo.com", timeout=10)
    method, path = client.return_value.request.call_args.args
    assert method == "GET" and path.startswith("/transactions?")
    assert "fake-secret" not in path
    query = parse_qs(urlsplit(path).query)
    assert query["account_id"] == ["acc_demo"]
    assert query["since"] == ["2026-01-02T00:00:00Z"]
    assert query["before"] == ["2026-01-03T00:00:00Z"]
    client.return_value.close.assert_called_once()


def test_split_and_dedupe(client):
    middle = debit(created="2026-01-02T12:00:00Z")
    client.return_value.getresponse.side_effect = [
        reply([middle] * 100),
        reply([middle, debit(id="new")]),
        reply([middle]),
    ]
    assert [row["id"] for row in bank.fetch()] == ["tx_demo", "new"]


@pytest.mark.parametrize("status", [301, 401, 403, 429, 503])
def test_http_errors_are_safe(client, status):
    response = reply(status=status)
    response.getheader.return_value = "500"
    client.return_value.getresponse.return_value = response
    with pytest.raises(bank.BankError) as exc:
        bank.fetch()
    assert "fake-secret" not in str(exc.value)
    response.read.assert_not_called()
    client.return_value.request.assert_called_once()
    if status == 429:
        assert exc.value.retry_after == 500


def test_timeout_sanitized(client):
    client.return_value.getresponse.side_effect = TimeoutError("fake-secret")
    with pytest.raises(bank.BankError) as exc:
        bank.fetch()
    assert "fake-secret" not in str(exc.value)
    client.return_value.close.assert_called_once()


@pytest.mark.parametrize(
    "row",
    [
        debit(account_id="other"),
        debit(currency="JPY"),
        debit(amount=True),
        debit(created="invalid"),
    ],
)
def test_invalid_feed_never_looks_empty(client, row):
    client.return_value.getresponse.return_value = reply([row])
    with pytest.raises(bank.BankError):
        bank.fetch()


def test_inconsistent_pages_do_not_hide_debits(client):
    client.return_value.getresponse.side_effect = [
        reply([debit()] * 100),
        reply([]),
        reply([]),
    ]
    with pytest.raises(bank.BankError, match="Incomplete"):
        bank.fetch()


def test_conflicting_debit(client):
    client.return_value.getresponse.return_value = reply([debit(), debit(amount=-2345)])
    with pytest.raises(bank.BankError, match="changed"):
        bank.fetch()


def test_incomplete_http_body(client):
    response = reply()
    response.getheader.return_value = "999"
    client.return_value.getresponse.return_value = response
    with pytest.raises(bank.BankError, match="Incomplete"):
        bank.fetch()


def test_slow_poll_not_published(client, monkeypatch):
    ticks = iter([0, 61])
    monkeypatch.setattr(bank.time, "monotonic", lambda: next(ticks))
    client.return_value.getresponse.return_value = reply()
    with pytest.raises(bank.BankError, match="stale"):
        bank.fetch()
