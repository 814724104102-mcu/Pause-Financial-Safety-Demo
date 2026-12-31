from datetime import datetime, timezone
import pytest

from live.statements import parse_csv


def test_inr_and_masking():
    rows = parse_csv("""\ufeffTxn Date,Value Date,Narration,Withdrawal Amt.,Deposit Amt.,Chq./Ref.No.
03/01/2026,04/01/2026,UPI/123456789012/alice@upi,"₹1,20,000.50",,ABC
02/01/2026,03/01/2026,Card 1234 5678 9012 3456,12.50,,DEF
02/01/2026,03/01/2026,Card 1234 5678 9012 3456,12.50,,DEF
02/01/2026,03/01/2026,Salary,,50000,GHI""")
    assert len(rows) == 2
    assert rows[0]["timestamp"] == int(
        datetime(2026, 1, 1, 18, 30, tzinfo=timezone.utc).timestamp()
    )
    assert rows[0]["merchant"] == "Card [number]"
    assert rows[1]["amount"] == 120000.50
    assert rows[1]["id"].startswith("in-day-")
    assert "alice" not in str(rows) and "123456" not in str(rows)


def test_timed_upi():
    rows = parse_csv("""Date,Time,Payee,Amount (INR),DR/CR,UTR
2026-01-01,05:30,Shop,10,Dr,10
2026-01-01,05:30,Shop,10,DR,11
2026-01-01,05:30,Shop,10,Cr,12""")
    assert len(rows) == 2 and rows[0]["id"] != rows[1]["id"]
    assert rows[0]["timestamp"] == int(
        datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()
    )
    assert rows[0]["id"].startswith("in-txn-")


def test_signed():
    assert (
        len(parse_csv("Date,Merchant,Amount\n01-01-2026,A,-123\n02-01-2026,B,50")) == 1
    )


@pytest.mark.parametrize(
    "text",
    [
        "",
        "bad",
        "Date,Description,Debit\n01/01/2026,Test,1.001",
        "Date,Description,Debit\n31/02/2026,Test,1",
        "Date,Description,Debit\n01/01/2026,Test,NaN",
        "Date,Description,Debit,Currency\n01/01/2026,Test,10,USD",
        "Date,Description,Debit\n" + "01/01/2026,Test,1\n" * 501,
        "Date,Description,Debit,Reference\n01/01/2026,A,1,123\n01/01/2026,B,1,123",
        "Date,Description,Amount,Type\n01/01/2026,A,100,UNKNOWN",
    ],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_csv(text)
