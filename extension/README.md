# Pause browser check

An optional Chrome Manifest V3 extension. It runs only when you click its icon. No API key, account, background service, remote request, telemetry, persistent storage or browsing history permission is needed.

1. Open chrome://extensions and enable Developer mode.
2. Choose **Load unpacked** and select this extension directory.
3. Open an ordinary HTTP or HTTPS page. Optionally highlight text in the main page, then click Pause once. Only select text you intend to check.
4. Read the warnings. Close the popup to discard the results.

The activeTab and scripting permissions grant temporary access to the active tab. The popup checks the current address and up to 4,096 selected characters. It avoids focused form fields, does not scan frames or read full page contents and does not follow links. Restricted browser pages may permit only URL checks. This tool does not watch transactions or read QR images.

Rules cover potential UPI refund traps, KYC pressure, OTP requests, screen sharing and digital arrest threats. English, Hindi and Tamil phrases are supported on a best-effort basis. A warning is not proof of fraud. A missing warning is not evidence of safety.

Run `node test.mjs` with Node 20+ from this directory. For a manual check select “Scan QR to receive cashback” on an ordinary page and open Pause. The popup should warn about UPI authorization. Repeat without a selection to verify URL-only scope.
