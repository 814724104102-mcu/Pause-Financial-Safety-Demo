from types import SimpleNamespace

import pytest

from live import sandbox


@pytest.fixture
def clock(monkeypatch):
    clock = [10000]
    monkeypatch.setattr(
        sandbox,
        "time",
        SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[0]),
    )
    return clock


def grant(s, account="campus"):
    return s.action("/sandbox/grant", {"account": account, "consent": True})


def test_grant_and_revoke(clock):
    s = sandbox.Sandbox()
    base = s.action("/sandbox/status", {})
    assert len(base["accounts"]) == 3 and not base["account"]
    for consent in [1, "yes", False, None]:
        with pytest.raises(ValueError):
            s.action("/sandbox/grant", dict(account="campus", consent=consent))
    with pytest.raises(ValueError):
        grant(s, "unknown")
    for account in base["accounts"]:
        view = grant(s, account["id"])
        assert view["expires"] == 10900 and not view["items"] and not view["running"]
        with pytest.raises(ValueError):
            grant(s)
        s.action("/sandbox/inject", dict(scenario="burst"))
        assert s.action("/sandbox/revoke", {}) == base


def test_stream_expiry(clock):
    s = sandbox.Sandbox()
    initial = s.snapshot()
    grant(s)
    s.action("/sandbox/start", dict(interval=2))
    for _ in range(110):
        clock[0] += 2
        s.tick()
    view = s.snapshot()
    assert len(view["items"]) == 100
    assert all(row["score"] < 30 for row in view["items"])
    s.action("/sandbox/pause", {})
    clock[0] += 10
    s.tick()
    assert s.snapshot()["items"] == view["items"]
    clock[0] = 10900
    s.tick()
    assert s.snapshot() == initial
    with pytest.raises(ValueError):
        s.action("/sandbox/start", dict(interval=2))


@pytest.mark.parametrize(
    "scenario,count", [("duplicate", 2), ("burst", 5), ("large", 1), ("refund", 1)]
)
def test_inject_review_reset(scenario, count):
    s = sandbox.Sandbox()
    initial = s.snapshot()
    balance = grant(s)["balance"]
    view = s.action("/sandbox/inject", dict(scenario=scenario))
    rows = view["items"]
    assert len(rows) == count and len({r["id"] for r in rows}) == count
    assert rows[0]["score"] >= 30 and rows[0]["reasons"] and rows[0]["advice"]
    assert round(view["balance"] * 100) + sum(
        round(x["amount"] * 100) for x in rows
    ) == round(balance * 100)
    updated = s.action("/sandbox/review", dict(id=rows[0]["id"]))
    assert updated["items"][0]["reviewed"] and not rows[0]["reviewed"]
    assert s.action("/sandbox/reset", {}) == initial


def test_invalid_actions_are_atomic():
    s = sandbox.Sandbox()
    for path, data in [
        ("start", {"interval": 2}),
        ("inject", dict(scenario="ordinary")),
    ]:
        with pytest.raises(ValueError):
            s.action("/sandbox/" + path, data)
    view = grant(s)
    for path, data in [
        ("start", dict(interval=2.0)),
        ("start", dict(interval=True)),
        ("inject", dict(scenario=[])),
        ("review", dict(id="bad")),
        ("other", {}),
    ]:
        with pytest.raises(ValueError):
            s.action("/sandbox/" + path, data)
        assert view == s.snapshot()
    for _ in range(3):
        s.action("/sandbox/inject", dict(scenario="large"))
    before = s.snapshot()
    with pytest.raises(ValueError):
        s.action("/sandbox/inject", dict(scenario="large"))
    assert before == s.snapshot()
