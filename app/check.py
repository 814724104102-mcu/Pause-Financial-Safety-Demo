"""Synthetic payment requests. Never collect account details or message text."""

LIMITS = {"Under ₹500": 499, "₹500 – ₹2,000": 2000, "₹2,000 – ₹10,000": 10000}


def payment(form: dict, typical: str) -> dict:
    raw = str(form.get("amount", "")).strip()
    if not (
        raw.isascii() and raw.isdigit() and len(raw) <= 7 and 1 <= int(raw) <= 1000000
    ):
        raise ValueError("Enter a whole demo amount from ₹1 to ₹10,00,000.")
    amount = int(raw)
    limit = LIMITS.get(typical)
    unusual = limit is not None and amount > limit
    urgent = bool(form.get("urgent"))
    secret = bool(form.get("secret"))
    unknown = bool(form.get("unknown"))
    irreversible = bool(form.get("irreversible"))
    signals = [
        label
        for flag, label in [
            (urgent, "Pressure to pay immediately"),
            (secret, "Asked to keep the payment secret"),
            (unknown, "Unverified recipient"),
            (irreversible, "Difficult to reverse"),
            (unusual, "Above your usual amount"),
        ]
        if flag
    ]
    value = (
        95
        if amount >= 25000
        else 65
        if amount >= 5000
        else 35
        if amount >= 1000
        else 10
    )
    return dict(
        id="custom",
        channel="pay",
        name="Payment check",
        hint="Your latest example",
        sender="Demo recipient",
        initials="DR",
        handle="Simulation",
        time="Now",
        body="Fictional transfer · "
        + ", ".join(signals or ["No selected warning signs"]),
        amount=f"₹{amount:,}",
        manipulation=min(100, urgent * 55 + secret * 75),
        baseline_mismatch=95 if unusual else 15 if limit else 35,
        value=value,
        irreversibility=100 if irreversible else 25,
        channel_trust=5 if unknown else 85,
        headline="Check the payment independently",
        reason="These details are warning signs, not proof of fraud."
        if signals
        else "A low score cannot establish that a payment is safe.",
        signals=signals or ["No selected warning signs"],
        baseline_note=f"Usual band: {typical or 'unset'}. "
        + ("Above the upper limit." if unusual else "No upper-limit breach detected."),
        value_note=f"Example amount ₹{amount:,}. Larger amounts increase potential loss.",
        reversibility_note="Recovery may be difficult."
        if irreversible
        else "Recovery is never guaranteed.",
        trust_note="Recipient is unverified."
        if unknown
        else "Known names can be impersonated.",
        verify_channel="Use a number you already trust",
        verify_step="Contact the recipient independently and confirm the amount and destination.",
        lesson="Never let urgency or secrecy replace an independent check.",
    )
