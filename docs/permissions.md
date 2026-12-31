# India integration and release gates

Pause is a local, single-user risk checker. It has no regulatory approval, connection to NPCI or Indian bank, or authority to send, freeze, cancel or intercept payments. Treat this as an engineering checklist. Confirm current eligibility, data handling and permitted use in writing with the relevant regulated partner. The roles and contracts depend on the service.

## Decide what access is actually needed

| Service | Who must authorize it | Minimum request |
|---|---|---|
| Offline checks and statement import | Account holder or authorized operator | Voluntary user-supplied file or text. Do not collect banking credentials. |
| Android monitoring | Device owner and user of the selected account | Notification access and notification display permission. Android's access is broad. Only monitor the selected app. No SMS, contacts, accessibility or screen capture access is needed. |
| Read-only INR activity | A bank with an approved transaction feed or an eligible regulated Financial Information User (FIU) working with a licensed Account Aggregator and participating Financial Information Provider | A permitted fraud-prevention use case, customer opt-in for specified accounts, data fields, period, retention, frequency, expiry and revocation. AA is consented data sharing, not transaction control. It does not guarantee real-time notifications. A technology vendor cannot claim FIU status by integrating an SDK. |
| UPI payee name enquiry | Sponsor PSP bank, acquiring bank or authorized provider whose product explicitly supports this use | Written entitlement to the relevant beneficiary enquiry, consent where applicable, user-initiated lookup limits, test VPAs, display and retention rules. QR names and handles are untrusted claims. Do not build a bulk name lookup. |
| Merchant collection | Authorized bank or payment aggregator | Merchant onboarding, KYB/KYC, approved merchant identifier, settlement terms, verified payment-status callbacks, refunds and dispute procedures. This does not give access to a customer's other UPI activity. |
| Consumer UPI app | Sponsor payment service provider bank and applicable NPCI onboarding or approval for a third-party application provider (TPAP) | Bank-supported onboarding, device binding, approved PIN entry flow, certification, dispute handling, complaint channels and operating procedures. A normal UPI ID is insufficient. |
| A hold or decline before authorization | Bank or payment provider controlling that specific transaction | Explicit contractual authority and an approved synchronous decision interface, thresholds, timeouts, override and liability rules. Pause cannot enforce a block inside unrelated apps. |

## What to provide to the engineering team

1. Legal entity and product owner, requested role, bank or regulated partner name, written confirmation of approved use and supported products. Submit incorporation, PAN, GST if applicable, ownership and KYC records directly through the partner's secure onboarding channel.
2. **Non-secret sandbox material first**. Provide API version, permitted documentation, field map, synthetic event samples, consent state transitions, retry semantics, error codes, test plan and provider contact. Specify whether transactions are posted, pending or reversed. This version takes only finalized debit records.
3. Ask the partner for separate sandbox and production access as required. Provision confidential client IDs/secrets, signing keys, mTLS certificates or webhook verification keys through a restricted secret manager. Arrange allowlisted egress addresses and approved HTTPS endpoints if applicable. Grant only scoped test access to the integration service. Do not expose the desktop listener to the internet.
4. Before production, confirm privacy notice, retention and deletion, data residency, applicable Indian privacy and RBI sectoral requirements, security assessment and remediation, incident reporting, support, reconciliation, operational limits and documented approval after UAT. Check the Play Console disclosure and Android permission requirements separately.
5. Do not share OTPs, UPI PINs, account passwords, real customer statements, private keys or production secrets in GitHub, chat, screenshots or tickets. GitHub permissions cover code only.

Official starting points for current requirements include [NPCI](https://www.npci.org.in/) (UPI roles and responsibilities), [RBI](https://www.rbi.org.in/) (current Account Aggregator directions and payment data requirements), [ReBIT](https://rebit.org.in/) (AA specifications), [Sahamati](https://sahamati.org.in/) (ecosystem onboarding) and [Android](https://developer.android.com/reference/android/service/notification/NotificationListenerService). These references do not imply endorsement.

## Local adapter contract

This is a Pause-specific handoff for a **separate trusted adapter on the same computer**. It is not a bank webhook or an AA API. No adapter, licensed relationship or live account is bundled. The adapter must use the provider's approved SDK, authenticate delivery, validate consent and freshness before each forward, reject replays and handle provider-specific signing, retries and consent withdrawal. Never tunnel, proxy or forward the local port.

Set the following only on a private, authorized installation. The adapter shares the feed key, never the browser launch URL.

- PAUSE_FEED_KEY is a fresh 32-byte random secret encoded as unpadded URL-safe Base64. Rotate it and the scope for each session.
- PAUSE_FEED_SCOPE is a unique opaque grant alias of 8–96 ASCII letters, digits, underscores or hyphens, tied by the adapter to exactly one authorized account. Do not use an account number or customer identifier.
- PAUSE_FEED_UNTIL is the Unix expiry in seconds, no later than consent expiry. The server independently ends after eight hours. For shorter provider retention limits use the shorter duration.

Launch Pause and explicitly enable the feed in Indian bank activity. CSV statements and the partner feed are mutually exclusive. No active feed means no debit ingestion. The adapter sends POST requests to http://127.0.0.1:8765/partner/debit with Content-Type application/json and Authorization Bearer followed by the feed key. This endpoint rejects browser origins and has no read access. Use a unique pseudonymous event ID, an alias for the merchant, integer paise, and current Unix seconds. Replace example fields before use.

```json
{"type":"posted_debit","scope":"grant_demo01","id":"event_001","currency":"INR","amount_paise":12500,"merchant":"Example shop","timestamp":1760000000}
```

A debit must be from the last 24 hours with at most 30 seconds forward clock skew. HTTP 200 returns accepted or duplicate. HTTP 400 indicates invalid data or a conflicting ID. HTTP 403 indicates an unauthorized, expired or inactive request. HTTP 409 indicates capacity (500 unique events). Stop and reconcile rather than silently dropping events. A late record can change a later risk assessment. The dashboard refreshes about every three seconds. A listening indicator is not proof of bank connectivity. No durable recovery or reversal reconciliation is provided.

On withdrawal the adapter must immediately stop forwarding, revoke the upstream grant, and send the following with the same authorization.

```json
{"type":"revoked","scope":"grant_demo01"}
```

Local revocation clears the feed and disables the key for this process. It cannot cancel upstream access. Clear credentials in the launching environment before restarting. Stop the adapter and upstream grant separately, including after a crash. The desktop is not an authoritative ledger. Use synthetic records for all pre-release tests.
