# Pause · UPI and financial safety

[![Checks](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml/badge.svg)](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml)

Pause flags risky requests and unusual debit activity. It runs on your computer, with a separate opt-in Android notification monitor. The original scripted scenarios are available in the [training simulator](docs/simulator.md).

![Pause UPI dashboard with a mismatched payment amount](docs/india.png)

## Banking sandbox

Follow the local startup steps below, open **Banking sandbox**, choose a fictional INR account and grant demo access. Click **Start feed** for simulated UPI payments every 2, 5 or 10 seconds. Try **Duplicate charge** and click **Simulate**, then expand the alert and mark it reviewed. No API key, bank login or transfer is involved.

![Sandbox showing a duplicate debit and an open alert](docs/sandbox.png)

* Switch between everyday payments, duplicates, rapid transfers, large debits and an already-approved fake refund collect request. All scenarios debit fictional balances. Risk scores indicate warning signs, never confirmation of fraud.
* Playback continues when you switch tabs inside Pause. Pause stops automatic payments. Reset, revoke, session shutdown or 15-minute consent expiry clears the sandbox. It never changes real feed settings.
* The balance covers the entire simulated session. Charts, alerts and history cover the latest 100 transactions. Each batch advances the risk engine by ten simulated minutes to avoid false speed alerts. Timestamps show actual playback time in IST.
* The dashboard subscribes to authenticated local `POST /sandbox/stream` for newline-delimited JSON snapshots. It reconnects automatically and falls back to status requests if the stream fails. Sandbox data stays in memory and separate from the authorized partner feed.

## India first

[Indian bank permissions and integration checklist](docs/permissions.md) · Pause has a local, opt-in debit ingestion interface for a separately authorized adapter. It does not ship an Indian bank connection or payment initiation.

**Never enter your UPI PIN to receive a refund.** If you have lost money, immediately contact your bank on a verified channel, call **1930** and report at [cybercrime.gov.in](https://cybercrime.gov.in/). The Emergency panel helps save a personal incident report. It does not file a complaint.

- **UPI / QR** reads one payment QR from a photo or a pasted UPI ID/payment URI. Compare the name and amount you expected with the encoded fields. A matching name is only a text match. Verify the actual beneficiary in your bank app before paying. No UPI PIN or payment authorization is collected.
- **Link** inspects addresses locally for misleading domains, hidden destinations, unsafe schemes and suspicious banking language. It never follows a link. There is no live reputation lookup.
- **Message** checks redacted messages or email, including English, Hindi and Tamil scam patterns. The language picker changes key safety guidance and extraction language. The rest of the interface is in English.
- **Indian bank activity** imports a single INR statement for spending analytics, duplicate checks, unusual amounts and bursts of transactions. See [CSV format and India bank access limits](docs/india.md). Only use a statement you are authorized to view. Clear it before leaving. No live NPCI or Indian bank connection is supplied.
- **Trusted circle** holds up to three consenting contacts in the current tab. Call and draft SMS links open a compatible device app. Nothing is sent automatically. Only use a trusted phone number you already know.
- **Practice and personal limits** let you rehearse common scams and set an INR review threshold. A profile name, contacts and threshold last until the tab is reloaded. Scores of 20–39 prompt a reminder, 40–59 independent checking, 60–79 a 30-second wait, and 80–100 a stop warning with a trusted-contact option. The timer delays only the review acknowledgement. It cannot lock external payment apps.
- Install the optional [Chrome extension](extension/README.md) to check the current URL and selection on demand, or the [Android companion](android/README.md) for real-time alerts on notifications from one selected app. Neither sends its activity to the dashboard.

## Start on your computer

From the repository root, use Python 3.12. The text and bank dashboard runs without Reflex. For QR, image tools and optional authenticator support install the following packages in your Python environment.

```sh
python -m pip install -r requirements-live.txt
python -m live
```

Open the full private URL printed in your terminal on the same machine. The dashboard binds to 127.0.0.1 on port 8765 (override with PAUSE_PORT). The fragment contains a session secret. The page removes it after loading. To reconnect after a reload, use the original terminal URL. Do not share the URL, expose the port, run on shared infrastructure or put it behind a public proxy.

- **Message** scores redacted text while you type. Signals include requests for credentials, secrecy, urgent payments and pressure to install remote access tools. Do not paste sensitive data.
- **Payment** checks a proposed amount and merchant alias. Cold-start thresholds support GBP, INR, EUR and USD. Available bank history is compared only within the same currency. The form sends no payment.
- **Bank activity** reads debits from one authorized Monzo GBP account after you choose Start monitoring. See [account setup](docs/bank.md). No account is connected by default. Transactions are fetched about once per minute. Posting delays, rate limits and network errors affect timing. Check the last successful sync before relying on the display.
- **Desktop alerts** are optional. Keep the dashboard open to receive generic notifications for new high-concern debits. Existing rows are visible in the dashboard. Browser permission and background tab throttling affect delivery. Marking a payment reviewed changes only this session.

Rules flag repeated charges, bursts of payments, unusually large amounts and merchants outside recent history. Scores 30–59 suggest review and 60–100 indicate high concern. These are heuristic points, not calibrated probabilities. There are false alarms and missed scams. Pause cannot confirm fraud, authenticate a recipient, block bank transactions or recover money. For an unrecognized payment, contact the bank directly through a verified channel.

## Local media and login options

Images must be PNG, JPEG or WebP up to 6 MB and 12 megapixels. For OCR install Tesseract with English and the desired language data, e.g. Debian packages tesseract-ocr-eng, tesseract-ocr-hin and tesseract-ocr-tam. Check extraction for mistakes. QR decoding uses ZXing independently of Tesseract.

For voice analysis, install [whisper.cpp](https://github.com/ggml-org/whisper.cpp) with whisper-cli on PATH and point PAUSE_WHISPER_MODEL to your local multilingual model file. Provide authorized mono 16 kHz 16-bit PCM WAV recordings up to 90 seconds. The server uses a temporary file for transcription and removes it on normal completion. Review the transcript for errors. A transcript can also be pasted directly. Audio processing does not detect synthetic voices.

Access is single-user by design. For optional launch authentication, install google-auth-oauthlib and set PAUSE_GOOGLE_CLIENT_FILE to a Google Desktop OAuth client JSON outside this checkout and PAUSE_GOOGLE_EMAIL to your authorized address. The browser login requests only email identity and verifies the ID token and email before starting the server. To add an authenticator challenge, provision a separate private Base32 seed in your authenticator and PAUSE_TOTP_SECRET using a secret manager. Never use a bank code or store seeds in Git. The checks guard launch, not access to a running session by someone who has its private URL. They do not protect against someone controlling the local OS.

## Android device monitoring

[Pause Device setup and device test checklist](android/README.md) · Android 8.1 or later.

After reviewing Android's broad notification permission, explicitly select one app and start monitoring. Only newly posted notifications from that app are checked during the session. The companion has no network permission, stores no message history and does not share data with the desktop dashboard. It cannot see content hidden by Android. Stop monitoring and revoke access in Android settings when finished. Debug APKs from successful Android workflow runs are for testing only.

## Privacy and shutdown

The local session lasts at most eight hours. The local server holds bank history and review status in memory. Stop and clear removes the current feed and discards in-flight results. Other open tabs may display old information until refreshed. **Closing a tab does not stop polling.** Use End session or press Ctrl+C in the terminal to shut down and invalidate the local access secret. Unset bank credentials and revoke provider access when finished. Use a private device and trusted browser, since extensions or local users may have access to displayed information.

## Verification

```sh
python -m pip install -r requirements.txt pytest
python -m pytest -q
sh android/test.sh
```

With Python Playwright and Chromium at /usr/bin/chromium, run `python -m scripts.live_check` to exercise the dashboard with synthetic data. Run `node extension/test.mjs` for the browser extension. The bank connector tests mock HTTP responses and do not test provider eligibility. Android instructions cover building and physical-device checks. The live dashboard and simulation have separate processes and state.
