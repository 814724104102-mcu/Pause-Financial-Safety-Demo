import pyotp
import pytest

from live import access


def test_login(monkeypatch):
    monkeypatch.setenv("PAUSE_GOOGLE_CLIENT_FILE", "client.json")
    monkeypatch.setenv("PAUSE_GOOGLE_EMAIL", "")
    with pytest.raises(SystemExit):
        access.unlock()
    monkeypatch.setenv("PAUSE_GOOGLE_EMAIL", "demo@example.org")
    monkeypatch.setattr(access, "google_identity", lambda *_: False)
    with pytest.raises(SystemExit):
        access.unlock()
    monkeypatch.setattr(access, "google_identity", lambda *_: True)
    secret = pyotp.random_base32()
    monkeypatch.setenv("PAUSE_TOTP_SECRET", secret)
    monkeypatch.setattr(access.getpass, "getpass", lambda _: "bad")
    with pytest.raises(SystemExit):
        access.unlock()
    monkeypatch.setattr(access.getpass, "getpass", lambda _: pyotp.TOTP(secret).now())
    access.unlock()
