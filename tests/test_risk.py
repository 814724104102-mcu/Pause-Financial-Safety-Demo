import pytest

from live.risk import analyze, assess


def debit(i, amount=10, merchant="Cafe", currency="GBP", timestamp=10000):
    return dict(
        id=str(i),
        amount=amount,
        currency=currency,
        merchant=merchant,
        timestamp=timestamp,
    )


def test_duplicate_is_time_and_currency_scoped():
    current = debit(1)
    for prior in (
        debit(1),
        debit(2, timestamp=10001),
        debit(2, timestamp=9699),
        debit(2, currency="USD"),
    ):
        assert assess(current, [prior])["score"] == 0
    assert (
        assess(current, [debit(2, merchant="  CAFE ", timestamp=9700)])["score"] >= 60
    )


def test_velocity_counts_distinct_debits():
    previous = [debit(i, amount=i) for i in range(1, 5)]
    assert assess(debit(9), previous)["score"] >= 60
    assert assess(debit(9), [previous[0]] * 10)["score"] == 0


def test_baseline_and_merchant():
    history = [debit(i, merchant=str(i), timestamp=100) for i in range(5)]
    result = assess(debit(9, amount=45, merchant="private merchant"), history)
    assert result["score"] >= 60
    assert "private merchant" not in str(result)
    assert assess(debit(9, amount=45, currency="INR"), history)["score"] == 0
    assert assess(debit(9, amount=10, merchant="2"), history)["score"] == 0
    assert assess(debit(9, amount=1000), [])["score"] >= 30


@pytest.mark.parametrize("amount", [0, -2, float("inf"), float("nan")])
def test_invalid_debits(amount):
    with pytest.raises(ValueError):
        assess(debit(0, amount=amount), [])


@pytest.mark.parametrize(
    "message",
    [
        "Kindly send your O\u200bTP 432789",
        "Police! Pay now or face arrest",
        "URGENT transfer to safe account https://example.org",
        "Install AnyDesk",
        "You won a lottery. Pay processing fee urgently",
        "Keep it secret and send money",
    ],
)
def test_text_triage(message):
    result = analyze(message)
    assert 60 <= result["score"] <= 100
    assert result["reasons"] and result["advice"]
    assert "432789" not in str(result)
    assert "example.org" not in str(result)


def test_ordinary_message_and_warning():
    assert analyze("See you for lunch.")["score"] == 0
    assert analyze("Your OTP is 123456. Never share this OTP.")["score"] == 0
    assert analyze("Don't share your PIN. Send your OTP to me.")["score"] >= 60


@pytest.mark.parametrize(
    "message",
    [
        "Never install AnyDesk.",
        "Do not share your screen.",
        "Do not tell anyone your PIN.",
        "Never forward your passcode.",
    ],
)
def test_routine_anti_fraud_warnings(message):
    assert analyze(message)["score"] < 30


def test_credential_request_after_warning():
    assert (
        analyze("Do not give out your password. OTP please send to me")["score"] >= 60
    )
