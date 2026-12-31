import pytest

from live.india import analyze, inspect_link, inspect_upi


def test_payment_matching_is_not_identity_verification():
    payment = "upi://pay?pa=private%40bank&pn=My+Shop&am=150.00&cu=INR"
    result = inspect_upi(payment, "my shop", "150")
    assert result["details"]["amount"] == "INR 150.00"
    assert result["details"]["name"] == "Text matches only"
    assert "private" not in str(result)
    assert inspect_upi(payment, "Other Shop")["score"] >= 60
    assert inspect_upi(payment, expected_amount="150.01")["score"] >= 60
    assert inspect_upi("abc@bank", "Shop", 20)["score"] >= 60
    assert inspect_upi("abc@bank")["score"] < 30


@pytest.mark.parametrize(
    "text",
    [
        "upi://pay?pa=a@bank&PA=b@bank",
        "upi://pay?pa=a@bank&am=10&am=10",
        "upi://pay?pa=a@bank&am=0",
        "upi://pay?pa=a@bank&am=1e6",
        "upi://pay?pa=a@bank&am=1.123",
        "upi://pay?pa=a@bank&cu=USD",
        "upi://pay?pa=a@bank&pn=%E2%80%AE",
        "upi://pay?pa=a@bank&tn=Refund",
        "upi://pay?pa=a@bank&tn=%FF",
        "upi://pay?pa=a@bank&tn=%ZX",
        "upi://collect?pa=a@bank",
        "not a payment",
        "a@b@bank",
        "upi://pay?am=20",
    ],
)
def test_pause_on_ambiguous_or_suspicious_payment(text):
    assert inspect_upi(text)["score"] >= 60


@pytest.mark.parametrize(
    "url",
    [
        "https://bank.example@fake.test/login?secret=123",
        "http://127.0.0.1/update",
        "javascript:alert(1)",
        "https://[bad",
        "https://bank-login.example",
        "https://example.org/update.apk",
        "https://a.com:65536",
        "https://bank.test\\@other.test",
    ],
)
def test_suspicious_links(url):
    result = inspect_link(url)
    assert result["score"] >= 60
    assert "secret" not in str(result)


def test_links_do_not_fetch_or_return_private_query(monkeypatch):
    def forbid(*args):
        pytest.fail("network access")

    monkeypatch.setattr("socket.getaddrinfo", forbid)
    result = inspect_link("https://example.org/x?token=private")
    assert result["details"] == {"host": "example.org"}
    assert "private" not in str(result)
    assert inspect_link("https://bit.ly/123")["score"] >= 30
    assert inspect_link("https://аpple.example")["score"] >= 30


@pytest.mark.parametrize(
    "text",
    [
        "रिफंड के लिए QR स्कैन करें",
        "जल्दी पैसे भेजो",
        "ओटीपी बताओ",
        "உடனே பணம் அனுப்பவும்",
        "பணம் பெற QR ஸ்கேன் செய்யவும்",
        "OTP அனுப்பவும்",
        "Approve this UPI collect request for a refund",
        "Digital arrest!",
        "Share OTP 123456",
        "PIN batao",
    ],
)
def test_indian_scam_cues(text):
    result = analyze(text)
    assert 60 <= result["score"] <= 100
    assert result["reasons"]
    assert "123456" not in str(result)


def test_no_flag_for_ordinary_reminders():
    assert analyze("Never share your OTP.")["score"] == 0
    assert analyze("कल मिलते हैं")["score"] == 0


@pytest.mark.parametrize(
    "uri",
    [
        "upi://mandate?pa=account@bank&am=150",
        "upi://autopay?pa=account@bank&am=150",
        "upi://pay?pa=user@bank&recurrence=MONTHLY",
        "upi://pay?pa=user@bank&tn=Auto%20Pay",
        "upi://pay?pa=user@bank&%75mn=abc",
    ],
)
def test_recurring_authority_is_explicit(uri):
    result = inspect_upi(uri)
    assert result["score"] >= 60
    assert any("mandate" in reason for reason in result["reasons"])


@pytest.mark.parametrize(
    "params",
    [
        "am=10&%61m=100",
        "am=10&tn=thanks%26am%3D100",
        "pn=alice%253Fpa%253Dbob",
        "am=10&mam=20",
        "am=10&mam=bad",
        "url=https%3A%2F%2Fx.test%2Fapp.apk",
        "url=https%3A%2F%2Fx.test&redirect=javascript:foo",
    ],
)
def test_ambiguous_payment_parameters(params):
    assert inspect_upi("upi://pay?pa=user@bank&" + params)["score"] >= 60


@pytest.mark.parametrize(
    "path",
    [
        "/install.%61pk?campaign=1",
        "/setup%252Eexe",
        "/file%00.pdf",
        "/%C0",
        "/redirect?next=https%3A%2F%2Funknown.example",
        "/%zz",
        "/?name=app%2eapk",
    ],
)
def test_encoded_url_fields(path):
    assert inspect_link("https://example.org" + path)["score"] >= 60


def test_ordinary_url_and_payment_encodings():
    assert (
        inspect_upi("upi://pay?pa=store%40bank&pn=A%26B&tn=Collection", "A&B")["score"]
        == 0
    )
    assert inspect_link("https://example.org/terms%20of%20use")["score"] == 0


def test_mandate_requests_and_warnings():
    assert analyze("Approve this UPI AutoPay to claim your refund")["score"] >= 60
    assert analyze("Never approve an unknown sender. Do not share OTP.")["score"] < 30
    assert (
        analyze("Never approve a UPI collect request to receive money.")["score"] < 30
    )
    assert analyze("Your UPI PIN is not required to receive money.")["score"] < 30
    assert analyze("Never share your OTP. Please send your PIN to me.")["score"] >= 60
