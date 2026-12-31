"""Read-only localhost interface for an authorized on-device INR adapter."""

import os
import re
import secrets
import time
import unicodedata

from . import risk

IDENTIFIER = re.compile(r"[a-zA-Z0-9_-]{8,96}")


class Feed:
    """Caller holds Monitor.lock. This interface grants no bank permissions."""

    def __init__(self):
        self._key = os.getenv("PAUSE_FEED_KEY", "")
        self.scope = os.getenv("PAUSE_FEED_SCOPE", "")
        self.until = int(os.getenv("PAUSE_FEED_UNTIL", "0"))
        if any((self._key, self.scope, self.until)) and not (
            re.fullmatch(r"[A-Za-z0-9_-]{43,128}", self._key)
            and IDENTIFIER.fullmatch(self.scope)
            and self.until > 0
        ):
            raise ValueError(
                "Invalid partner feed configuration. See docs/permissions.md."
            )
        self.active = False
        self.received = 0
        self.revoked = False

    def available(self):
        return bool(self._key) and not self.revoked and time.time() < self.until

    def authorized(self, auth):
        return self.available() and secrets.compare_digest(
            auth.encode(), ("Bearer " + self._key).encode()
        )

    def revoke(self):
        self.active = False
        self.revoked = True
        self.received = 0
        self._key = ""

    def accept(self, event, rows, reviews):
        if not self.active or not self.available() or event.get("scope") != self.scope:
            raise PermissionError
        if set(event) != {
            "scope",
            "id",
            "timestamp",
            "amount_paise",
            "merchant",
            "currency",
            "type",
        }:
            raise ValueError
        key, amount, merchant, ts = (
            event[k] for k in ("id", "amount_paise", "merchant", "timestamp")
        )
        now = int(time.time())
        if not (
            isinstance(key, str)
            and IDENTIFIER.fullmatch(key)
            and event["currency"] == "INR"
            and event["type"] == "posted_debit"
            and type(ts) is int
            and now - 86400 <= ts <= now + 30
            and type(amount) is int
            and 0 < amount <= 10**12
            and isinstance(merchant, str)
            and 0 < len(merchant.strip()) <= 80
            and not any(unicodedata.category(c).startswith("C") for c in merchant)
            and "@" not in merchant
            and not re.search(r"\d{6}", merchant)
        ):
            raise ValueError
        incoming = dict(
            id="feed-" + key,
            merchant=merchant.strip(),
            currency="INR",
            amount=amount / 100,
            timestamp=ts,
        )
        for row in rows:
            if row["id"] == incoming["id"]:
                if any(row[k] != v for k, v in incoming.items()):
                    raise ValueError
                return "duplicate"
        if len(rows) >= 500:
            raise OverflowError
        # Re-evaluate only the affected suffix when a late posting arrives.
        index = next((i for i, r in enumerate(rows) if r["timestamp"] > ts), len(rows))
        history = rows[:index]
        for row in [incoming, *rows[index:]]:
            result = risk.assess(row, history)
            if result["score"] > row.get("score", 0):
                reviews.discard(row["id"])
            history.append({**row, **result})
        rows[:] = history
        self.received = now
        return "accepted"
