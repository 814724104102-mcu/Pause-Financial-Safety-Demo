"""Local, bounded imports of single-account INR statements."""

import csv
import hashlib
import io
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from decimal import Decimal

_IST = timezone(timedelta(hours=5, minutes=30))
_COLUMNS = {
    "date": {
        "date",
        "datetime",
        "txndate",
        "transactiondate",
        "transactiondatetime",
        "txndatetime",
        "valuedate",
    },
    "time": {"time", "transactiontime", "txntime"},
    "merchant": {
        "description",
        "merchant",
        "merchantname",
        "payee",
        "narration",
        "remarks",
        "particulars",
        "transactiondetails",
        "details",
    },
    "debit": {
        "debit",
        "debitamount",
        "debitamt",
        "withdrawal",
        "withdrawals",
        "withdrawalamt",
        "withdrawalamount",
    },
    "credit": {
        "credit",
        "creditamount",
        "creditamt",
        "deposit",
        "deposits",
        "depositamt",
        "depositamount",
    },
    "amount": {"amount", "txnamount", "transactionamount"},
    "type": {
        "type",
        "drcr",
        "crdr",
        "debitcredit",
        "creditdebit",
        "transactiontype",
        "txntype",
    },
    "reference": {
        "ref",
        "refno",
        "reference",
        "referenceno",
        "referencenumber",
        "utr",
        "rrn",
        "transactionid",
        "txnid",
        "upitransactionid",
        "upirefno",
        "chqrefno",
        "refnochequeno",
    },
    "currency": {"currency", "currencycode", "ccy", "transactioncurrency"},
    "status": {"status", "transactionstatus", "txnstatus"},
}
_MONEY = re.compile(
    r"(?:₹|INR|RS\.?)?\s*([+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3})(?:\.[0-9]{1,2})?)",
    re.I,
)


def _money(raw):
    if raw in ("", "-", "--"):
        return Decimal(0)
    match = _MONEY.fullmatch(raw)
    if not match or len(raw) > 30:
        raise ValueError
    value = Decimal(match[1].replace(",", ""))
    if abs(value) > 10**12:
        raise ValueError
    return value


def _timestamp(value):
    date, _, clock = re.sub(r"(?<=[0-9])T(?=[0-9])", " ", value).partition(" ")
    for pattern in (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d-%b-%Y",
        "%d-%b-%y",
    ):
        try:
            day = datetime.strptime(date, pattern)
            break
        except ValueError:
            pass
    else:
        raise ValueError
    if clock:
        for fmt in ("%H:%M:%S", "%H:%M", "%I:%M %p", "%I:%M:%S %p"):
            try:
                day = datetime.combine(
                    day.date(), datetime.strptime(clock.strip(), fmt).time()
                )
                break
            except ValueError:
                pass
        else:
            raise ValueError
    return int(day.replace(tzinfo=_IST).timestamp()), bool(clock)


def _masked(raw):
    text = unicodedata.normalize("NFKC", raw[:512])
    text = re.sub(r"[^\s/]+@[^\s/]+", "[address]", text)
    text = re.sub(r"(?:\d[ -]?){5,}\d", "[number]", text)
    return " ".join(text.split())[:100] or "Unknown recipient"


def _parse(text):
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), strict=True)
    keys = next(reader, [])
    headers = [re.sub("[^a-z0-9]", "", h.lower()) for h in keys]
    columns = {}
    for name, aliases in _COLUMNS.items():
        matches = [
            i
            for i, key in enumerate(headers)
            if key in aliases
            or (
                name in ("debit", "credit", "amount")
                and key.removesuffix("inr").removesuffix("rs") in aliases
            )
        ]
        if name == "date" and len(matches) > 1:
            matches = [i for i in matches if headers[i] != "valuedate"]
        if len(matches) > 1:
            raise ValueError("Ambiguous columns. Keep one column per field.")
        if matches:
            columns[name] = matches[0]
    if not {"date", "merchant"} <= columns.keys() or not {
        "amount",
        "debit",
    }.intersection(columns):
        raise ValueError("Provide Date, Description and Debit or Amount.")
    if "amount" in columns and ("debit" in columns or "credit" in columns):
        raise ValueError("Choose either Debit or Amount.")
    rows = {}
    occurrences = {}
    debits = {"dr", "debit", "withdrawal", "paid", "sent"}
    credits = {"cr", "credit", "deposit", "received", "refund"}
    count = 0
    for cells in reader:
        if not cells:
            continue
        count += 1
        if count > 500:
            raise ValueError("Maximum 500 statement rows.")
        if len(cells) != len(keys):
            raise ValueError(
                "Unexpected column count. Quote amounts containing commas."
            )
        row = {field: cells[index].strip() for field, index in columns.items()}
        if row.get("currency", "INR").upper() != "INR":
            raise ValueError("Expected INR.")
        timestamp, timed = _timestamp((row["date"] + " " + row.get("time", "")).strip())
        status = row.get("status", "success").casefold()
        if status in {
            "declined",
            "failed",
            "cancelled",
            "canceled",
            "reversed",
            "refunded",
        }:
            continue
        if status not in {
            "success",
            "successful",
            "completed",
            "posted",
            "settled",
            "pending",
            "processed",
        }:
            raise ValueError("Unknown transaction status.")
        kind = row.get("type", "").lower().rstrip(".")
        if "type" in columns and kind not in debits | credits:
            raise ValueError("Expected DR or CR.")
        value = _money(row.get("debit", row.get("amount", "")))
        if "debit" in columns:
            credit = _money(row.get("credit", ""))
            if value < 0 or credit < 0 or (credit and value):
                raise ValueError("Check debit and credit columns.")
            if not value:
                if kind not in debits and (credit or kind in credits):
                    continue
                raise ValueError("Missing debit or credit.")
            if kind in credits:
                raise ValueError("Debit labelled as credit.")
        else:
            if not value or (value < 0 and kind in credits):
                raise ValueError("Missing or contradictory amount.")
            if kind in credits or (not kind and value > 0):
                continue
            value = abs(value)
        ref = row.get("reference", "")
        signature = (timestamp, timed, value, row["merchant"])
        if ref.lower() in ("", "-", "0", "--", "na", "n/a", "none", "null"):
            # Without a stable payment ID, identical rows may represent repeated
            # transfers. Preserve each occurrence rather than hiding a duplicate.
            occurrences[signature] = occurrences.get(signature, 0) + 1
            ref = "row:" + repr(
                (
                    timestamp,
                    timed,
                    int(value * 100),
                    row["merchant"],
                    occurrences[signature],
                )
            )
        else:
            ref = "ref:" + ref
        token = hashlib.sha256(ref.encode()).hexdigest()
        if token in rows and rows[token][0] != signature:
            raise ValueError("Conflicting rows share a reference.")
        rows[token] = (
            signature,
            dict(
                id=("in-txn-" if timed else "in-day-") + token,
                amount=float(value),
                currency="INR",
                merchant=_masked(row["merchant"]),
                timestamp=timestamp,
            ),
        )
    if not count:
        raise ValueError("No statement rows.")
    if not rows and "amount" in columns and "type" not in columns:
        raise ValueError(
            "No negative debits. Add a Type column or use Debit for outgoing amounts."
        )
    return sorted(
        (record for _, record in rows.values()), key=lambda record: record["timestamp"]
    )


def parse_csv(text: str) -> list[dict]:
    """Parse all rows before publishing any result. Never echo sensitive input."""
    if not isinstance(text, str) or len(text) > 1_000_000 or "\0" in text:
        raise ValueError("Expected a CSV of at most one million characters.")
    try:
        return _parse(text)
    except (ValueError, csv.Error, OverflowError):
        raise ValueError(
            "Check INR statement columns, dates, amounts and unique references (max 500 rows)."
        ) from None
