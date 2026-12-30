import asyncio

import pytest

from app.check import payment
from app.states.firewall_state import FirewallState
from app.states.guardian_state import GuardianState, SCENARIOS, _score, _level


@pytest.mark.parametrize("value", ["", "-10", "0", "3.5", "1000001", "nan", "1e5"])
def test_amount_bounds(value):
    with pytest.raises(ValueError):
        payment({"amount": value}, "")


def test_thresholds_and_demo_coverage():
    assert [_level(n) for n in [0, 19, 20, 39, 40, 59, 60, 79, 80, 100]] == [
        1,
        1,
        2,
        2,
        3,
        3,
        4,
        4,
        5,
        5,
    ]
    assert {item["level"] for item in SCENARIOS} == set(range(1, 6))


def test_personalized_check():
    normal = payment({"amount": "1500"}, "₹500 – ₹2,000")
    unusual = payment({"amount": "1500"}, "Under ₹500")
    assert _score(normal) < _score(unusual)
    danger = payment(
        dict(amount="25000", unknown=True, urgent=True, secret=True, irreversible=True),
        "Under ₹500",
    )
    assert _level(_score(danger)) == 5
    assert _level(_score(payment({"amount": "50"}, "Under ₹500"))) == 1


def test_overlapping_packets():
    f = FirewallState(_reflex_internal_init=True)
    f._begin_scan(SCENARIOS[0])
    f._begin_scan(SCENARIOS[-1])
    assert f.packets[1]["verdict"] == "allowed"
    f._finalise()
    f._push({**f.packets[0], "id": "heartbeat", "verdict": "allowed"})
    f._resolve("stopped", True)
    assert [p["verdict"] for p in f.packets] == ["allowed", "stopped", "allowed"]
    assert f.inspected == f.allowed + f.held + f.blocked == 2
    generation = f.scan_generation
    f.reset_firewall()
    assert not f.packets and f.scan_generation > generation


def test_intervention_gates():
    g = GuardianState(_reflex_internal_init=True)
    g.active_id = SCENARIOS[-1]["id"]
    g.overlay_open = True
    asyncio.run(g.continue_anyway())
    asyncio.run(g.confirm_override())
    assert g.overlay_open and not g.events
    g.active_id = "family_emergency"
    g.cooldown_left = 1
    g.verify_ack = True
    asyncio.run(g.continue_anyway())
    assert g.overlay_open and not g.events
    generation = g.generation
    g.dismiss()
    assert g.generation > generation and not g.verify_ack and not g.overlay_open
