# Connect a Monzo account

This optional connector reads recent GBP debits for a single authorized account. It uses the [Monzo developer API](https://docs.monzo.com/#transactions). Eligibility, access duration and mobile approval requirements depend on Monzo. There is no bank connection when either credential is unset.

1. Use a private machine and an account you own or are explicitly authorized to monitor. Confirm the account holder consents to showing transaction data in Pause.
2. Follow Monzo's [authentication instructions](https://docs.monzo.com/#authentication). Approve access in the Monzo app if prompted. Obtain the matching GBP account ID through Monzo's [accounts endpoint](https://docs.monzo.com/#accounts). Never enter banking passwords, PINs or one-time codes in Pause.
3. Provide the values to the local monitoring server only. For Bash, use the same terminal where you will launch it.

```bash
read -rs -p 'Monzo API access token: ' MONZO_ACCESS_TOKEN
echo
read -rs -p 'Monzo account ID: ' MONZO_ACCOUNT_ID
echo
export MONZO_ACCESS_TOKEN MONZO_ACCOUNT_ID
```

Do not commit these values, put them in browser storage, or pass them on a command line. Use a separate shell for other processes. The connector makes only HTTPS GET requests to the transactions endpoint. A token may have additional permissions. Keep it confidential and revoke it through Monzo when finished. To disconnect, stop the monitor and run `unset MONZO_ACCESS_TOKEN MONZO_ACCOUNT_ID` before restarting it.

## What appears

Each poll requests the preceding 24 hours of transactions. Only negative GBP amounts without a decline or reversal marker enter the feed. Pending debits may change or disappear. Merchant labels fall back to the transaction description, which can contain personal information. Pause does not guarantee settlement, detect every fraud, reverse transfers or block bank payments.

Detection latency includes bank posting delays plus the interval until the next successful poll. If a token expires, approve access again and restart with fresh credentials. A rate limit, timeout, invalid data or incomplete 24-hour window produces an error instead of an empty successful feed. A full page triggers smaller overlapping time windows with ID deduplication, up to 15 requests per poll. Pause rejects conflicting debit records across pages, missing child-page debits and polls that take longer than 60 seconds. A successful sync only establishes when Pause read the interface, never how recently Monzo received the underlying payments. For account concerns use a verified bank channel directly.

The connector tests use mocked HTTP responses. They do not establish that any specific account or token is eligible.
