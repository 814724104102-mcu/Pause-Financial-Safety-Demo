"""Local triage rules. Scores are warning points, not fraud probabilities."""

import re
import unicodedata
from math import isfinite
from statistics import median


def _normalized(value: str) -> str:
    text = unicodedata.normalize("NFKC", value).casefold()
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Cf").split())


def _result(flags: list[tuple[int, str]], advice: str) -> dict:
    return {
        "score": min(100, sum(points for points, _ in flags)),
        "reasons": [reason for _, reason in flags],
        "advice": advice,
    }


# Conservative review thresholds in major units for cold-start accounts.
_LARGE = {"GBP": 1000, "USD": 1250, "EUR": 1200, "INR": 100000}


def assess(transaction: dict, history: list[dict]) -> dict:
    """Compare one debit with distinct earlier debits from the same account."""
    amount = transaction["amount"]
    if not isfinite(amount) or amount <= 0:
        raise ValueError("Expected a positive debit amount")
    currency = transaction["currency"].upper()
    now = transaction["timestamp"]
    merchant = _normalized(transaction["merchant"])
    seen = {transaction["id"]}
    amounts = []
    known = set()
    rapid = 0
    duplicate = False
    for row in history:
        age = now - row["timestamp"]
        if row["id"] in seen or age < 0 or row["currency"].upper() != currency:
            continue
        if not isfinite(row["amount"]) or row["amount"] <= 0:
            continue
        seen.add(row["id"])
        amounts.append(row["amount"])
        name = _normalized(row["merchant"])
        if name:
            known.add(name)
        if age <= 300 and not any(
            str(key).startswith("in-day-") for key in (row["id"], transaction["id"])
        ):
            rapid += 1
            if merchant and name == merchant and row["amount"] == amount:
                duplicate = True

    flags = []
    if duplicate:
        flags.append((65, "Same merchant and amount paid within five minutes."))
    if rapid >= 2:
        flags.append((65 if rapid >= 4 else 40, "Several payments in five minutes."))
    if len(known) >= 3 and merchant and merchant not in known:
        flags.append((15, "Merchant absent from recent payment history."))
    if len(amounts) >= 5 and amount >= 4 * median(amounts):
        flags.append((50, "At least four times the recent median in this currency."))
    elif amount >= _LARGE.get(currency, float("inf")):
        flags.append((35, "Large payment for this currency's review threshold."))

    if sum(weight for weight, _ in flags) >= 30:
        advice = (
            "Check the payment in your bank app. If unrecognized, freeze the affected "
            "card if applicable and contact the bank immediately through an official channel."
        )
    elif len(amounts) < 5:
        advice = (
            "Limited history for this currency. Verify the payment in your bank app."
        )
    else:
        advice = "These checks cannot confirm legitimacy. Report unfamiliar payments to your bank."
    return _result(flags, advice)


_SECRET = r"\b(?:otp|one[ -]time (?:password|passcode|code)|verification code|security code|pin|cvv|password|passcode)\b"
_DISCLOSE = r"\b(?:share|send|tell|confirm|provide|enter|read out|give|reply with|forward|type)\b"
# Remove routine bank safety warnings before testing for disclosure requests.
_WARNING = (
    r"\b(?:never|do not|don't|don’t|must not)\s+(?:ever\s+)?"
    + _DISCLOSE
    + r"[^.!?]{0,35}?"
    + _SECRET
)


def _requests(text: str) -> str:
    """Suppress familiar warnings without hiding a follow-up instruction."""
    text = _normalized(text)
    text = re.sub(_WARNING, "", text)
    text = re.sub(
        _SECRET + r"\s+(?:must|should|can) (?:not|never) be (?:shared|given|sent)\b",
        "",
        text,
    )
    text = re.sub(
        _SECRET
        + r"\s+(?:is |are )?(?:never |not )(?:needed|required) (?:for|to receive) (?:a )?(?:refund|money)",
        "",
        text,
    )
    return re.sub(
        r"\b(?:never|do not|don['’]t|must not) (?:ever )?"
        r"(?:share your screen|approve (?:a |an |any )?(?:upi )?(?:collect requests?|mandates?|auto[ -]?pay)|"
        r"scan (?:a |any )?qr(?: code)?|install (?:anydesk|teamviewer))\b",
        "",
        text,
    )


def analyze(text: str) -> dict:
    """Inspect English-language cues locally. No raw text is returned or stored."""
    message = _requests(text)
    flags = []

    def flag(pattern: str, points: int, reason: str):
        if re.search(pattern, message):
            flags.append((points, reason))

    if re.search(_DISCLOSE + r"[^.!?]{0,45}?" + _SECRET, message) or re.search(
        _SECRET
        + r"\s+(?:please\s+)?(?:send|share|forward|tell)\s+(?:it\s+)?(?:to\s+)?(?:us|me|here)\b",
        message,
    ):
        flags.append((80, "Request to disclose a security code or credential."))
    flag(
        r"\b(?:urgent(?:ly)?|immediately|right now|act now|within \d+ minutes?|last chance|final warning|asap|pay now)\b",
        25,
        "Pressure to act quickly.",
    )
    flag(
        r"\b(?:pay|payment request|send money|transfer|wire|deposit|upi|scan (?:the |this )?qr|processing fee|gift cards?|crypto(?:currency)?)\b",
        20,
        "Payment or transfer language.",
    )
    flag(
        r"\b(?:keep (?:this |it )?secret|do not tell|don['’]t tell|tell no one|stay on the line)\b(?![^.!?]{0,25}\b(?:otp|pin|password|code)\b)",
        45,
        "Pressure to avoid independent advice.",
    )
    flag(
        r"\b(?:arrest|police|court order|suspended|account (?:is |will be )?(?:blocked|frozen|locked)|kyc (?:expired|pending))\b",
        35,
        "Authority or account restriction language.",
    )
    flag(
        r"\b(?:safe account|security account|remote access|anydesk|teamviewer|share your screen|screen sharing)\b",
        65,
        "Possible remote access or account redirection request.",
    )
    flag(
        r"(?:https?://|www\.|\b(?:bit\.ly|tinyurl\.com)/)",
        15,
        "Includes a link whose destination has not been verified.",
    )
    flag(
        r"\b(?:you(?:['’]ve| have)? won|lottery|guaranteed returns?|claim your (?:prize|reward))\b",
        35,
        "Unexpected reward or guaranteed return.",
    )
    if sum(weight for weight, _ in flags) >= 30:
        advice = (
            "Pause. Do not click, pay or share codes. Contact the sender independently "
            "using a saved number or official app."
        )
    else:
        advice = (
            "Limited English-language checks only. Verify independently before acting."
        )
    return _result(flags, advice)
