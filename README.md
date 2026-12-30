# Pause · Financial safety

[![Checks](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml/badge.svg)](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml)

Pause flags risky requests and unusual debit activity. It runs on your computer, with a separate opt-in Android notification monitor. The original scripted scenarios are available in the [training simulator](docs/simulator.md).

![Pause dashboard](docs/live.png)

## Start on your computer

From the repository root, use Python 3.12. The live dashboard uses the standard library and does not require Reflex, an AI service or a bank connection.

```sh
python -m live
```

Open the full private URL printed in your terminal on the same machine. The dashboard binds to 127.0.0.1 on port 8765 (override with PAUSE_PORT). The fragment contains a session secret. The page removes it after loading. To reconnect after a reload, use the original terminal URL. Do not share the URL, expose the port, run on shared infrastructure or put it behind a public proxy.

- **Message** scores redacted English text while you type. Signals include requests for credentials, secrecy, urgent payments and pressure to install remote access tools. Do not paste sensitive data.
- **Payment** checks a proposed amount and merchant alias. Cold-start thresholds support GBP, INR, EUR and USD. Available bank history is compared only within the same currency. The form sends no payment.
- **Bank activity** reads debits from one authorized Monzo GBP account after you choose Start monitoring. See [account setup](docs/bank.md). No account is connected by default. Transactions are fetched about once per minute. Posting delays, rate limits and network errors affect timing. Check the last successful sync before relying on the display.
- **Desktop alerts** are optional. Keep the dashboard open to receive generic notifications for new high-concern debits. Existing rows are visible in the dashboard. Browser permission and background tab throttling affect delivery. Marking a payment reviewed changes only this session.

Rules flag repeated charges, bursts of payments, unusually large amounts and merchants outside recent history. Scores 30–59 suggest review and 60–100 indicate high concern. These are heuristic points, not calibrated probabilities. There are false alarms and missed scams. Pause cannot confirm fraud, authenticate a recipient, block bank transactions or recover money. For an unrecognized payment, contact the bank directly through a verified channel.

## Android device monitoring

[Pause Device setup and device test checklist](android/README.md) · Android 8.1 or later.

After reviewing Android's broad notification permission, explicitly select one app and start monitoring. Only newly posted notifications from that app are checked during the session. The companion has no network permission, stores no message history and does not share data with the desktop dashboard. It cannot see content hidden by Android. Stop monitoring and revoke access in Android settings when finished. Debug APKs from successful Android workflow runs are for testing only.

## Privacy and shutdown

The local server holds bank history and review status in memory. Stop and clear removes the current feed and discards in-flight results. Other open tabs may display old information until refreshed. **Closing a tab does not stop polling.** Press Ctrl+C in the terminal to shut down and invalidate the local access secret. Unset bank credentials and revoke provider access when finished. Use a private device and trusted browser, since extensions or local users may have access to displayed information.

## Verification

```sh
python -m pip install -r requirements.txt pytest
python -m pytest -q
sh android/test.sh
```

With Python Playwright and Chromium at /usr/bin/chromium, run `python -m scripts.live_check` to exercise the dashboard with synthetic data. The bank connector tests mock HTTP responses and do not test provider eligibility. Android instructions cover building and physical-device checks. The live dashboard and simulation have separate processes and state.
