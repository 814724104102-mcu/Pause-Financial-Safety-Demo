"""Ephemeral UPI practice ledger. Caller serializes actions and ticks."""

import secrets
import time
from collections import deque
from copy import deepcopy

from . import india, risk

# Monetary values in the ledger are integer paise. No provider endpoints here.
_ACCOUNTS = {
    "campus": ("Campus wallet", "campus@pause.invalid", 35_000_000),
    "family": ("Family account", "family@pause.invalid", 62_500_000),
    "business": ("Studio account", "studio@pause.invalid", 95_000_000),
}
_SCENARIOS = {
    "ordinary": "Everyday payment",
    "duplicate": "Duplicate charge",
    "burst": "Rapid transfers",
    "large": "Unusually large debit",
    "refund": "Fake refund (approved)",
}
_ROUTINE = (
    ("Station Chai", 6_550, "Food"),
    ("City Metro", 8_000, "Transport"),
    ("Green Cart", 19_900, "Groceries"),
    ("Campus Canteen", 12_500, "Food"),
    ("Paper Corner", 14_950, "Stationery"),
    ("Neighbourhood Dairy", 9_600, "Groceries"),
)
_SPECIAL = {
    "duplicate": (("Quick Basket", 49_900, "Shopping"),) * 2,
    "burst": tuple(
        (f"Recipient {i + 1}", 10_000 + 500 * i, "Transfer") for i in range(5)
    ),
    "large": (("New beneficiary", 10_500_000, "Transfer"),),
    "refund": (("Refund help desk", 29_900, "Approved collect request"),),
}
_MAX_ROWS = 100
_LIFETIME = 15 * 60


class Sandbox:
    def __init__(self):
        self.revoke()

    def revoke(self):
        self.account = ""
        self.expires = 0
        self.running = False
        self.interval = 5
        self._deadline = 0
        self._next = 0
        self._paise = 0
        self._routine = 0
        self._clock = 0
        self._items = deque(maxlen=_MAX_ROWS)
        self._history = deque(maxlen=_MAX_ROWS)

    def _expire(self):
        if self.account and (
            time.monotonic() >= self._deadline or time.time() >= self.expires
        ):
            self.revoke()

    def snapshot(self):
        self._expire()
        return {
            "accounts": [
                dict(id=key, name=name, vpa=vpa)
                for key, (name, vpa, _) in _ACCOUNTS.items()
            ],
            "account": self.account,
            "balance": self._paise / 100,
            "expires": self.expires,
            "running": self.running,
            "interval": self.interval,
            "scenarios": [dict(id=k, name=v) for k, v in _SCENARIOS.items()],
            "items": deepcopy(list(reversed(self._items))),
        }

    def _emit(self, scenario):
        if scenario == "ordinary":
            batch = (_ROUTINE[self._routine % len(_ROUTINE)],)
        else:
            batch = _SPECIAL[scenario]
        if sum(paise for _, paise, _ in batch) > self._paise:
            raise ValueError("Insufficient fictional balance. Reset before retrying.")

        # Each batch advances ten minutes in the simulated payment history.
        # Wall-clock playback speed must not itself trigger velocity alerts.
        self._clock += 600
        now = int(time.time())
        for offset, (merchant, paise, category) in enumerate(batch):
            debit = dict(
                id="sandbox-" + secrets.token_hex(12),
                amount=paise / 100,
                merchant=merchant,
                currency="INR",
                timestamp=self._clock + offset,
            )
            result = risk.assess(debit, self._history)
            if scenario == "refund":
                warning = india.analyze(
                    "Approve this UPI collect request to receive a refund."
                )
                result = dict(
                    score=max(warning["score"], result["score"]),
                    reasons=warning["reasons"] + result["reasons"],
                    advice=warning["advice"],
                )
            self._history.append(debit)
            self._paise -= paise
            self._items.append(
                {
                    **debit,
                    **result,
                    "timestamp": now,
                    "reviewed": False,
                    "category": category,
                    "scenario": scenario,
                }
            )
        if scenario == "ordinary":
            self._routine += 1

    def tick(self):
        self._expire()
        if self.running and time.monotonic() >= self._next:
            if self._paise < _ROUTINE[self._routine % len(_ROUTINE)][1]:
                self.running = False
                return
            self._emit("ordinary")
            self._next = time.monotonic() + self.interval

    def action(self, path, data):
        self._expire()
        if not isinstance(data, dict):
            raise ValueError
        if path == "/sandbox/status":
            return self.snapshot()
        if path in ("/sandbox/reset", "/sandbox/revoke"):
            self.revoke()
        elif path == "/sandbox/grant":
            account = data.get("account")
            if (
                self.account
                or data.get("consent") is not True
                or not isinstance(account, str)
                or account not in _ACCOUNTS
            ):
                raise ValueError
            self.account = account
            self._paise = _ACCOUNTS[account][2]
            self._routine = list(_ACCOUNTS).index(account) * 2
            self.expires = int(time.time()) + _LIFETIME
            self._deadline = time.monotonic() + _LIFETIME
        elif not self.account:
            raise ValueError
        elif path == "/sandbox/start":
            interval = data.get("interval")
            if type(interval) is not int or interval not in (2, 5, 10):
                raise ValueError
            if not self.running:
                self._emit("ordinary")
            self.interval = interval
            self._next = time.monotonic() + interval
            self.running = True
        elif path == "/sandbox/pause":
            self.running = False
        elif path == "/sandbox/inject":
            scenario = data.get("scenario")
            if not isinstance(scenario, str) or scenario not in _SCENARIOS:
                raise ValueError
            self._emit(scenario)
        elif path == "/sandbox/review":
            for item in self._items:
                if item["id"] == data.get("id"):
                    item["reviewed"] = True
                    break
            else:
                raise ValueError
        else:
            raise ValueError
        return self.snapshot()
