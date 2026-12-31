"""Offline screening for Indian payment requests. No payee lookup or link fetching."""

import ipaddress
import re
import unicodedata
from decimal import Decimal
from urllib.parse import parse_qsl, unquote, urlsplit

from .risk import _requests, analyze as base_analyze

_UPI_ADVICE = (
    "Verify the recipient and amount independently in your UPI app. "
    "Approving a payment QR can send money. Receiving a refund never requires your UPI PIN."
)
_URL_ADVICE = (
    "Open your bank's app independently. This check only inspects the URL text "
    "and cannot verify ownership, redirects or page contents."
)


def _report(flags, advice, **details):
    return {
        "score": min(100, sum(points for points, _ in flags)),
        "reasons": [reason for _, reason in flags],
        "advice": advice,
        "details": details,
    }


def _clean(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _unsafe(text):
    return any(unicodedata.category(c).startswith("C") for c in text)


def _money(value):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value):
        raise ValueError
    amount = Decimal(value)
    if amount <= 0:
        raise ValueError
    return amount


_MANDATE = r"\b(?:mandate|auto[ -]?pay|recurring (?:debit|payment)|standing instruction|subscription)\b|ऑटोपे|தானியங்கி கட்டணம்"
_MANDATE_ADVICE = (
    "A mandate may authorize future debits. Confirm the maximum amount, frequency, "
    "payee and end date in the official app before authorizing anything."
)


def _parse_payment(text):
    if not text.lower().startswith("upi:"):
        return {"pa": text}
    parts = urlsplit(text)
    if parts.netloc.lower() != "pay" or parts.path not in ("", "/") or "#" in text:
        raise ValueError
    if re.search(r"%(?![0-9a-fA-F]{2})", text):
        raise ValueError
    fields = {}
    for key, value in parse_qsl(
        parts.query,
        keep_blank_values=True,
        strict_parsing=True,
        errors="strict",
        max_num_fields=64,
    ):
        key = key.lower()
        if not re.fullmatch(r"[a-z0-9_-]+", key) or key in fields or _unsafe(value):
            raise ValueError
        # Reject another decode pass or an apparent nested payment field.
        # A plain ampersand inside a name such as A%26B is fine.
        if re.search(r"%[0-9a-fA-F]{2}|[;&?#]\s*[a-z0-9_-]+\s*=", value, re.I):
            raise ValueError
        fields[key] = value
    return fields


def inspect_upi(text, expected_name="", expected_amount=""):
    flags = []
    try:
        text = text.strip()
        if not text or len(text) > 8192 or _unsafe(text):
            raise ValueError
        if re.match(r"upi://(?:mandate|autopay)(?:[/?]|$)", text, re.I):
            return _report(
                [(90, "UPI mandate or recurring authorization.")], _MANDATE_ADVICE
            )
        if re.match(r"upi://collect(?:[/?]|$)", text, re.I):
            return _report(
                [(90, "UPI collect request may debit your account.")], _UPI_ADVICE
            )
        fields = _parse_payment(text)
        vpa = fields.get("pa", "")
        if not re.fullmatch(
            r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}@[a-zA-Z0-9][a-zA-Z0-9.-]{0,63}", vpa
        ):
            raise ValueError
        amount = _money(fields["am"]) if "am" in fields else None
        expected = str(expected_amount).strip()
        target = _money(expected) if expected else None
    except (ValueError, AttributeError):
        return _report(
            [(90, "Malformed or ambiguous payment address, parameters or amount.")],
            _UPI_ADVICE,
        )

    if any(
        key.startswith(("mandate", "autopay", "recur"))
        or key
        in {
            "umn",
            "validitystart",
            "validityend",
            "amrule",
            "revokeable",
            "blockfund",
            "revokable",
            "revoke",
            "frequency",
            "validitystartdate",
            "validityenddate",
        }
        for key in fields
    ) or any(
        re.search(_MANDATE, _clean(fields.get(k, "")))
        for k in ("tn", "type", "txntype", "purpose")
    ):
        flags.append(
            (85, "Possible recurring mandate. Check debit limits, schedule and expiry.")
        )
    if fields.get("cu", "INR").upper() != "INR":
        flags.append((80, "Unexpected currency for this INR check."))
    if target and amount is None:
        flags.append((45, "No fixed amount to compare with the expected payment."))
    elif target and amount != target:
        flags.append((90, "Payment amount differs from the expected amount."))
    if "mam" in fields:
        try:
            minimum = _money(fields["mam"])
            if amount is not None and minimum > amount:
                raise ValueError
        except ValueError:
            flags.append(
                (
                    85,
                    "Minimum payment amount is invalid or conflicts with the requested amount.",
                )
            )
        flags.append((35, "Minimum amount specified. Check the final debit carefully."))
    claimed = _clean(fields.get("pn", ""))
    expected_name = _clean(str(expected_name or ""))
    comparison = "Unverified"
    if expected_name and not claimed:
        comparison = "Missing"
        flags.append((40, "No payee name supplied for comparison."))
    elif expected_name and claimed != expected_name:
        comparison = "Mismatch"
        flags.append((85, "Claimed recipient differs from the expected name."))
    elif expected_name:
        comparison = "Text matches only"
    link_scores = [
        inspect_link(fields[key])["score"]
        for key in ("url", "redirect", "callback")
        if key in fields
    ]
    if link_scores:
        flags.append(
            (
                max(40, *link_scores),
                "Payment includes a separate link. Verify it independently.",
            )
        )
    note = _clean(fields.get("tn", "") + " " + claimed)
    if re.search(_RECEIVE, note):
        flags.append(
            (85, "Payment described as money coming in. This would initiate a debit.")
        )
    if re.search(_CODE, note):
        flags.append((65, "Payment description mentions a credential."))
    if re.search(r"\bcollect\b", note):
        flags.append((40, "Collect language can disguise an outgoing payment."))
    local, handle = vpa.split("@")
    return _report(
        flags,
        _UPI_ADVICE,
        recipient=local[:1] + "•••@" + handle,
        amount=f"INR {amount:.2f}"
        if amount and fields.get("cu", "INR").upper() == "INR"
        else "Check in UPI app",
        name=comparison,
    )


def inspect_link(text):
    flags = []
    try:
        text = text.strip()
        if (
            not text
            or len(text) > 8192
            or _unsafe(text)
            or "\\" in text
            or any(c.isspace() for c in text)
        ):
            raise ValueError
        url = urlsplit(text)
        if (
            url.scheme not in ("http", "https")
            or not url.hostname
            or "%" in url.hostname
        ):
            raise ValueError
        if url.netloc.endswith(":") or url.hostname.endswith(".."):
            raise ValueError
        # Decode once for inspection only. Repeated encoding or control characters
        # are ambiguous across clients and must not be treated as trusted links.
        if re.search(r"%(?![0-9a-fA-F]{2})", text):
            raise ValueError
        path, query, fragment = [
            unquote(part, errors="strict")
            for part in (url.path, url.query, url.fragment)
        ]
        for part in (path, query, fragment):
            if _unsafe(part) or "\\" in part or re.search(r"%[0-9a-fA-F]{2}", part):
                raise ValueError
        host = url.hostname.rstrip(".").encode("idna").decode("ascii").lower()
        port = url.port
        try:
            ipaddress.ip_address(host)
        except ValueError:
            labels = host.split(".")
            if (
                len(host) > 253
                or len(labels) < 2
                or any(
                    not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                    for label in labels
                )
            ):
                raise ValueError
            if labels[-1].isdigit():
                flags.append((70, "Numeric host may obscure a network address."))
        else:
            flags.append((65, "Direct network address instead of a named website."))
    except (ValueError, AttributeError):
        return _report(
            [
                (
                    85,
                    "Malformed, ambiguous or unsupported URL. Use a full HTTPS address.",
                )
            ],
            _URL_ADVICE,
        )

    if url.username is not None:
        flags.append((85, "Text before @ can disguise the actual destination."))
    if url.scheme != "https":
        flags.append((35, "Connection does not use HTTPS."))
    if port is not None and port != (443 if url.scheme == "https" else 80):
        flags.append((20, "Unusual destination port."))
    if not url.hostname.isascii() or any(
        part.startswith("xn--") for part in host.split(".")
    ):
        flags.append((45, "Internationalized hostname. Check for lookalike letters."))
    if host.count(".") >= 4:
        flags.append((20, "Many subdomains may obscure the destination."))
    if any(
        host == short or host.endswith("." + short)
        for short in (
            "bit.ly",
            "tinyurl.com",
            "t.co",
            "cutt.ly",
            "shorturl.at",
            "rb.gy",
        )
    ):
        flags.append((45, "Short link hides the final destination."))
    if re.search(r"(?:kyc|upi|sbi|hdfc|icici|paytm|bank|refund)", host) and re.search(
        r"(?:verify|login|update|secure|claim|unlock)", host
    ):
        flags.append(
            (65, "Banking or refund wording combined with an action in the hostname.")
        )
    if re.search(
        r"(?:^|[?&])(?:url|redirect(?:_uri)?|next|return|target|continue)=(?:https?:)?//",
        query,
        re.I,
    ):
        flags.append((60, "Redirect field includes a second destination."))
    if re.search(r"\.(?:apk|exe|msi|scr)(?:$|[;/?&#])", path + "?" + query, re.I):
        flags.append((80, "Link points to an installable file."))
    return _report(flags, _URL_ADVICE, host=host)


_RECEIVE = r"refund|cash\s?back|\breceive\b|claim money|रिफंड|रिफ़ंड|पैसे वापस|प्राप्त|பணம் பெற|திரும்பப் பெற|ரீஃபண்ட்"
_CODE = r"\b(?:pin|otp|cvv)\b|पिन|ओटीपी|பின் எண்|ஓடிபி|ஓடிபீ"
_ACTION = r"बताएं|बताओ|भेजें|भेजो|साझा करें|डालें|दर्ज करें|சொல்ல|அனுப்ப|பகிர|உள்ளிட|bhejo|batao|daalo|\b(?:share|enter|send|provide|tell)\b"


def analyze(text):
    base = base_analyze(text)
    flags = []
    message = _requests(text)
    context = re.sub(
        r"never (?:enter|share)|do not (?:enter|share)|don['’]t (?:enter|share)|मत बताओ|साझा न करें|பகிர வேண்டாம்|பகிராதீர்கள்",
        "",
        message,
    )
    if re.search(_MANDATE, message) and re.search(
        r"\b(?:approve|activate|authorize|authorise|confirm|refund|cashback|accept|verify)\b|स्वीकृत|ஒப்புதல்",
        message,
    ):
        flags.append(
            (
                65,
                "A mandate may authorize future debits. Check the payee, limit and frequency.",
            )
        )
    if re.search(_RECEIVE, message) and re.search(
        r"collect|approve|qr|scan|स्कैन|ஸ்கேன்|" + _CODE, message
    ):
        flags.append(
            (
                85,
                "A refund or incoming payment is paired with a debit or verification request.",
            )
        )
    if re.search(r"collect request|upi collect|कलेक्ट रिक्वेस्ट|கலெக்ட்", message):
        flags.append((40, "A collect request can authorize a debit."))
    if any(
        re.search(_CODE, clause) and re.search(_ACTION, clause)
        for clause in re.split(r"[.!?।]", context)
    ) and not any("credential" in x for x in base["reasons"]):
        flags.append((80, "Possible request for a PIN or one-time code."))
    if re.search(r"digital arrest|डिजिटल अरेस्ट|डिजिटल गिरफ्तारी|டிஜிட்டல் கைது", message):
        flags.append(
            (
                80,
                "Digital arrest threat. Independently verify any claim of official authority.",
            )
        )
    if re.search(r"तुरंत|तुरन्त|जल्दी|உடனே|உடனடி|उसी समय|jaldi", message):
        flags.append((25, "Pressure to act quickly."))
    if re.search(r"खाता बंद|केवाईसी|கணக்கு முடக்க|கேஒய்சி|kyc", message) and re.search(
        r"update|link|block|बंद|अपडेट|முடக்க|புதுப்பி", message
    ):
        flags.append((45, "Possible KYC update or account suspension lure."))
    if re.search(r"पैसे भेज|भुगतान करें|பணம் அனுப்ப|பணம் செலுத்த", message):
        flags.append((40, "Payment request in the message."))
    score = min(100, base["score"] + sum(points for points, _ in flags))
    return {
        "score": score,
        "reasons": list(dict.fromkeys(base["reasons"] + [why for _, why in flags])),
        "advice": "Pause and verify using your bank's official app. Never share codes or enter a PIN to receive money. If money was lost in India, call 1930 promptly."
        if score >= 30
        else "Limited pattern checks only. Verify the sender independently.",
    }
