"""Read recent Monzo debits using the account holder's server-side token."""

import json
import os
import time
from datetime import datetime, timezone
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode

_HOST = "api.monzo.com"
_LIMIT = 100
_MAX_BYTES = 4 * 1024 * 1024


class BankError(RuntimeError):
    """Safe to display. Never include the request, response body or credentials."""

    def __init__(self, message: str, retry_after: int = 60):
        super().__init__(message)
        self.retry_after = retry_after


def _settings() -> tuple[str, str]:
    return (
        os.environ.get("MONZO_ACCESS_TOKEN", "").strip(),
        os.environ.get("MONZO_ACCOUNT_ID", "").strip(),
    )


def configured() -> bool:
    return all(_settings())


def _iso(seconds: float) -> str:
    return (
        datetime.fromtimestamp(seconds, timezone.utc).isoformat().replace("+00:00", "Z")
    )


def _page(account: str, token: str, start: float, end: float) -> list:
    query = urlencode(
        {
            "account_id": account,
            "since": _iso(start),
            "before": _iso(end),
            "limit": _LIMIT,
            "expand[]": "merchant",
        }
    )
    connection = HTTPSConnection(_HOST, timeout=10)
    try:
        # HTTPSConnection never follows redirects, so auth stays on the API host.
        connection.request(
            "GET",
            "/transactions?" + query,
            headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status == 429:
            wait = str(response.getheader("Retry-After") or "")
            seconds = (
                int(wait)
                if wait.isascii() and wait.isdigit() and len(wait) <= 9
                else 300
            )
            raise BankError(
                "Monzo rate limit reached. Polling paused.", max(60, seconds)
            )
        if response.status in (401, 403):
            raise BankError("Check Monzo authorization and in-app approval.", 300)
        if response.status != 200:
            raise BankError("Monzo transaction request failed. Check account access.")
        expected = response.getheader("Content-Length")
        raw = response.read(_MAX_BYTES + 1)
        if isinstance(expected, str) and int(expected) != len(raw):
            raise BankError("Incomplete Monzo response.")
        if len(raw) > _MAX_BYTES:
            raise BankError("Monzo response exceeded the size limit.")
        data = json.loads(raw)
        if not isinstance(data, dict) or not isinstance(data.get("transactions"), list):
            raise BankError("Unexpected Monzo response.")
        return data["transactions"]
    finally:
        connection.close()


def _debit(item: dict, account: str, start: float, end: float) -> dict | None:
    if not isinstance(item, dict) or item.get("account_id", account) != account:
        raise BankError("Unexpected Monzo transaction data.")
    if item.get("decline_reason") or item.get("reversed"):
        return None
    amount = item.get("amount")
    if type(amount) is not int:
        raise BankError("Invalid Monzo amount.")
    if amount >= 0:
        return None
    if item.get("currency") != "GBP":
        raise BankError("Only GBP-denominated Monzo accounts are supported.")
    identifier = item.get("id")
    created = item.get("created")
    if (
        not isinstance(identifier, str)
        or not identifier.strip()
        or not isinstance(created, str)
    ):
        raise BankError("Missing Monzo transaction details.")
    when = datetime.fromisoformat(created.replace("Z", "+00:00"))
    if when.tzinfo is None:
        raise BankError("Missing Monzo transaction time zone.")
    timestamp = when.timestamp()
    if not start <= timestamp <= end:
        return None
    merchant = item.get("merchant")
    name = merchant.get("name") if isinstance(merchant, dict) else None
    if not isinstance(name, str) or not name.strip():
        name = item.get("description")
    label = " ".join(name.split())[:100] if isinstance(name, str) else ""
    return dict(
        id=identifier,
        amount=-amount / 100,
        currency="GBP",
        merchant=label or "Unknown recipient",
        timestamp=int(timestamp),
    )


def fetch() -> list[dict]:
    """Read the past 24 hours, oldest first. Raise instead of returning partial data."""
    token, account = _settings()
    if not token or not account:
        raise BankError("Monzo is not configured.")
    end = time.time()
    start = end - 86400
    windows = [(start, end)]
    debits = {}
    observed = {}
    started = time.monotonic()
    try:
        # A full page might be truncated. Bisect with a one-second overlap and
        # deduplicate by transaction ID. Bound requests per poll for busy accounts.
        for _ in range(15):
            left, right = windows.pop()
            rows = _page(account, token, left, right)
            if time.monotonic() - started > 60:
                raise BankError("Monzo feed is stale. Try again shortly.")
            # Full pages are split for coverage, but any debit already observed
            # must still match a child page before publishing this snapshot.
            for row in rows:
                debit = _debit(row, account, start, end)
                if debit is None:
                    continue
                key = debit["id"]
                if observed.setdefault(key, debit) != debit:
                    raise BankError("Monzo transactions changed during sync.")
                if len(rows) < _LIMIT:
                    debits[key] = debit
            if len(rows) >= _LIMIT:
                if right - left <= 2:
                    break
                mid = (left + right) / 2
                windows.extend([(left, mid + 0.5), (mid - 0.5, right)])
                continue
            if not windows:
                if observed.keys() != debits.keys():
                    raise BankError("Incomplete Monzo transaction window.")
                return sorted(debits.values(), key=lambda item: item["timestamp"])
    except (OSError, HTTPException, ValueError, OverflowError, RecursionError):
        raise BankError("Monzo unavailable or returned invalid data.") from None
    raise BankError("Too many Monzo transactions to fetch a complete window.", 300)
