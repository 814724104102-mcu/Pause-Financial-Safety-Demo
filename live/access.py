"""Optional launch gates on a trusted single-user workstation."""

import getpass
import os


def google_identity(config, expected):
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.id_token import verify_oauth2_token

    flow = InstalledAppFlow.from_client_secrets_file(
        config,
        scopes=["openid", "https://www.googleapis.com/auth/userinfo.email"],
        autogenerate_code_verifier=True,
    )
    credentials = flow.run_local_server(
        host="127.0.0.1",
        port=0,
        timeout_seconds=180,
        access_type="online",
        authorization_prompt_message="Complete sign-in in your browser.",
    )
    claims = verify_oauth2_token(
        credentials.id_token, Request(), audience=flow.client_config["client_id"]
    )
    return (
        claims.get("email_verified") is True
        and claims.get("email", "").casefold() == expected.casefold()
    )


def unlock():
    config = os.getenv("PAUSE_GOOGLE_CLIENT_FILE")
    expected = os.getenv("PAUSE_GOOGLE_EMAIL", "").strip()
    if config or expected:
        if not config or not expected:
            raise SystemExit("Configure both Google settings or neither.")
        try:
            verified = google_identity(config, expected)
        except Exception:
            raise SystemExit(
                "Sign-in failed. Check the optional Google dependencies and desktop client configuration."
            ) from None
        if not verified:
            raise SystemExit("An authorized verified account is required.")
    secret = os.getenv("PAUSE_TOTP_SECRET")
    if secret:
        import pyotp

        code = getpass.getpass("Pause authenticator code (never a bank OTP): ")
        if not pyotp.TOTP(secret).verify(code):
            raise SystemExit("Invalid authenticator code.")
