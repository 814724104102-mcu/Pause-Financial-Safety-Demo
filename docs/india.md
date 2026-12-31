# Review an Indian bank or UPI statement

Use a private computer and an export you are authorized to read. Download one account's transactions through the bank or payment app's own statement feature. Use the CSV import in Pause's local monitor. Never share a PIN, password, OTP or full bank document with a third party.

## Prepare a CSV

Use UTF-8, a comma separator and a single header row. Remove cover sheets, totals and unneeded columns before import. Select at most 500 transaction rows per file. Use INR amounts with up to two decimal places and put commas inside quotes. The parser expects Indian Standard Time, day-first dates or ISO calendar dates. Use real timestamps when available.

```csv
Date,Time,Description,Debit,Reference
15/05/2026,10:10,Example books,249.00,fictional1
15/05/2026,10:12,Example clinic,"1,200.00",fictional2
```

- Bank exports may use Txn Date, Narration, Withdrawal Amt., Deposit Amt. and Chq./Ref.No. Positive withdrawal amounts are outgoing. Credit-only lines are skipped when a positive Credit value or explicit credit direction is present. Keep Debit and Credit together if the export includes incoming payments. A blank debit without a credit indicator fails validation.
- For UPI exports use Date, Payee, Amount, Type and UTR. Use DR or CR for direction. Without Type, only negative Amount values count as debits. For positive outgoing values, name the column Debit.
- Use one unique reference per payment. Identical rows with the same reference count once. Conflicting references fail the import. When references are absent or placeholders such as N/A, every occurrence counts separately, even for identical amounts, times and merchant labels. Remove genuinely duplicated export rows yourself. Date-only rows use midnight IST and cannot establish timing within a day.
- If a Status column is present, failed, declined, cancelled, reversed and refunded rows are excluded. Pending debits are included. Unexpected status labels and contradictory debit and credit fields invalidate the file.
- Retain only short merchant labels. Pause masks many long digit sequences and UPI addresses in displayed labels and hashes transaction references. This is **not anonymization**. Names and other personal information can remain. Remove sensitive material before import.

## Coverage

This is retrospective, limited to the supplied export. It does not provide live Indian bank connectivity, stop transfers or submit disputes. Some exports need manual column mapping. Use the bank's official channels to investigate unrecognized debits.

India's Account Aggregator (AA) ecosystem uses authorized, consent-based data sharing. A production integration requires an eligible regulated Financial Information User or appropriate regulated partner, participation by the relevant financial institution, onboarding with a licensed AA and a valid customer consent flow. Account ownership or CSV access alone does not grant API access. Pause does not claim AA approval.
