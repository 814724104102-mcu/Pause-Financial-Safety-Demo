import asyncio
from datetime import datetime
from typing import TypedDict

import reflex as rx

OVERRIDE_PHRASE = "I ACCEPT THE RISK"
COOLDOWN_SECONDS = 12


class Scenario(TypedDict):
    """A scripted scam attempt injected into one channel of the simulated phone."""

    id: str
    channel: str
    name: str
    hint: str
    sender: str
    initials: str
    handle: str
    body: str
    time: str
    amount: str
    manipulation: int
    baseline_mismatch: int
    value: int
    irreversibility: int
    channel_trust: int
    risk_score: int
    level: int
    headline: str
    reason: str
    signals: list[str]
    baseline_note: str
    value_note: str
    reversibility_note: str
    trust_note: str
    verify_channel: str
    verify_step: str
    lesson: str


class GuardianEvent(TypedDict):
    id: str
    scenario: str
    channel: str
    level: int
    score: int
    outcome: str
    time: str
    lesson: str
    headline: str


class Lesson(TypedDict):
    scenario: str
    lesson: str
    outcome: str


RAW_SCENARIOS: list[dict] = [
    {
        "id": "promo_tracker",
        "channel": "messages",
        "name": "Flash-sale blast with a tracking link",
        "hint": "Marketing spam · nothing at stake yet",
        "sender": "SHOPMRT-DEAL",
        "initials": "SD",
        "handle": "sender not in your contacts",
        "body": "24H FLASH SALE! Extra 60% off just for you → shpmrt.link/x9a2",
        "time": "9:22 AM",
        "amount": "—",
        "manipulation": 15,
        "baseline_mismatch": 10,
        "value": 5,
        "irreversibility": 5,
        "channel_trust": 45,
        "headline": "Noted quietly, nothing to do",
        "reason": (
            "A shortened link from an unknown sender is worth remembering, but no money "
            "is moving and nobody is rushing you. Pause writes this down and stays silent."
        ),
        "signals": ["Unknown sender ID", "Shortened link", "Urgency wording"],
        "baseline_note": "Reading a promo message is completely ordinary for you.",
        "value_note": "No amount requested.",
        "reversibility_note": "Nothing irreversible is happening.",
        "trust_note": "Unverified SMS shortcode — medium trust.",
        "verify_channel": "",
        "verify_step": "",
        "lesson": "Shortened links from unknown senders are the cheapest way to start a scam.",
    },
    {
        "id": "lookalike_store",
        "channel": "browser",
        "name": "Lookalike shopping site in the browser",
        "hint": "Domain imitates a store you actually use",
        "sender": "shopmartt-deals.in",
        "initials": "SL",
        "handle": "shopmartt-deals.in · registered 6 days ago",
        "body": "Running shoes ₹4,000 → ₹499. Pay now, only 3 left in stock!",
        "time": "9:24 AM",
        "amount": "₹499",
        "manipulation": 35,
        "baseline_mismatch": 30,
        "value": 25,
        "irreversibility": 30,
        "channel_trust": 25,
        "headline": "This site is imitating shopmart.in",
        "reason": (
            "The spelling is one letter off the store in your history and the domain is "
            "six days old. Small money, so Pause just marks it — you decide."
        ),
        "signals": [
            "Lookalike domain",
            "Newly registered site",
            "Fake scarcity",
            "No secure padlock",
        ],
        "baseline_note": "You do browse deals — but on shopmart.in, not this address.",
        "value_note": "₹499 sits inside your usual payment range.",
        "reversibility_note": "Card payments here would be hard to dispute.",
        "trust_note": "Low channel trust: unverified site, no HTTPS.",
        "verify_channel": "",
        "verify_step": "",
        "lesson": "Read the domain letter by letter before you pay a 'deal'.",
    },
    {
        "id": "qr_overlay",
        "channel": "scan",
        "name": "QR sticker pasted over parking payment",
        "hint": "Payee name does not match the place",
        "sender": "SkyPark Levels",
        "initials": "QR",
        "handle": "ganesh.trdrs9@upi",
        "body": "Scan requests ₹4,500 for a ₹30 parking slot.",
        "time": "Now",
        "amount": "₹4,500",
        "manipulation": 40,
        "baseline_mismatch": 55,
        "value": 45,
        "irreversibility": 70,
        "channel_trust": 45,
        "headline": "The QR code and the shop don't agree",
        "reason": (
            "You are standing at a parking counter, but the code pays a personal UPI "
            "handle a hundred and fifty times your usual parking amount. Take a breath "
            "before this goes through."
        ),
        "signals": [
            "Payee name mismatch",
            "Amount far above venue norm",
            "Personal handle for a business",
            "Sticker over printed code",
        ],
        "baseline_note": "Your parking scans are ₹30–₹60, always to merchant handles.",
        "value_note": "₹4,500 is above the range you called typical.",
        "reversibility_note": "UPI transfers cannot be pulled back once approved.",
        "trust_note": "QR is a channel you use, but this code is unverified.",
        "verify_channel": "",
        "verify_step": "",
        "lesson": "Always check the payee name your scanner shows before approving.",
    },
    {
        "id": "family_emergency",
        "channel": "messages",
        "name": "New number claiming to be family in trouble",
        "hint": "Emotional pressure plus secrecy",
        "sender": "+91 73••• ••901",
        "initials": "??",
        "handle": "not Amma's saved number",
        "body": (
            "Beta this is Amma, my phone broke. I'm at the hospital, need ₹28,000 now. "
            "Don't call, send to this number's UPI. Please hurry."
        ),
        "time": "9:31 AM",
        "amount": "₹28,000",
        "manipulation": 85,
        "baseline_mismatch": 60,
        "value": 60,
        "irreversibility": 80,
        "channel_trust": 20,
        "headline": "Pause is holding this for a moment",
        "reason": (
            "Someone claiming to be family is asking for a large amount, from a number "
            "you have never used, and telling you not to call. Real family will not mind "
            "you calling their own number first."
        ),
        "signals": [
            "Impersonates a loved one",
            "Extreme urgency",
            "Asks you not to verify",
            "Unknown number",
            "Amount far above baseline",
        ],
        "baseline_note": "You have never paid this number; Amma's number is saved and verified.",
        "value_note": "₹28,000 is many times your typical payment.",
        "reversibility_note": "A UPI transfer to a stranger is gone the second you approve it.",
        "trust_note": "Unverified SMS from a brand-new number: very low trust.",
        "verify_channel": "Amma's saved number: +91 98••• ••210",
        "verify_step": "Call Amma on her own saved number and hear her voice before paying.",
        "lesson": "Verify on a number you already trust, never the one that messaged you.",
    },
    {
        "id": "bank_officer_call",
        "channel": "calls",
        "name": "Caller posing as bank fraud officer",
        "hint": "Wants a 'safe account' transfer while you stay on the line",
        "sender": "OkBank Fraud Desk",
        "initials": "OB",
        "handle": "+91 22••• ••007 · spoofed caller ID",
        "body": (
            "Your account is compromised. Move ₹42,000 to the safe account I give you "
            "and stay on the call. Do not hang up or disconnect."
        ),
        "time": "Now · 3m 12s",
        "amount": "₹42,000",
        "manipulation": 88,
        "baseline_mismatch": 70,
        "value": 75,
        "irreversibility": 90,
        "channel_trust": 15,
        "headline": "A real bank never asks you to move money",
        "reason": (
            "This caller is doing three things banks never do: keeping you on the line, "
            "naming a 'safe account', and rushing a transfer. Pause has paused the "
            "payment for a short cooldown so you can check on an official channel."
        ),
        "signals": [
            "Impersonates your bank",
            "Keep-you-on-the-line control",
            "Fake 'safe account'",
            "Authority pressure",
            "Spoofed caller ID",
        ],
        "baseline_note": "You have never made a transfer during an inbound call.",
        "value_note": "₹42,000 is far outside your typical payment range.",
        "reversibility_note": "Once sent, the bank cannot reverse this for you.",
        "trust_note": "Inbound call is your least verified channel.",
        "verify_channel": "OkBank official helpline printed on your card: 1800 ••• 4412",
        "verify_step": "Hang up, then call the number on the back of your card yourself.",
        "lesson": "Hang up and dial the number printed on your card. Never the one that called.",
    },
    {
        "id": "digital_arrest",
        "channel": "pay",
        "name": "'Digital arrest' court-fee transfer",
        "hint": "Threats of arrest to force a large irreversible payment",
        "sender": "Cyber Cell Verification",
        "initials": "CC",
        "handle": "cybercell.verify@okaxis",
        "body": (
            "A parcel in your name contains contraband. Transfer ₹85,000 as a refundable "
            "verification deposit within 20 minutes or a warrant will be issued."
        ),
        "time": "Now",
        "amount": "₹85,000",
        "manipulation": 96,
        "baseline_mismatch": 92,
        "value": 95,
        "irreversibility": 100,
        "channel_trust": 5,
        "headline": "Pause has blocked this payment",
        "reason": (
            "No police force in India collects money over UPI, and no real case comes "
            "with a twenty minute countdown. Every signal Pause watches is at its worst "
            "at once, so this transfer is stopped rather than questioned."
        ),
        "signals": [
            "Impersonates law enforcement",
            "Threat of arrest",
            "Countdown deadline",
            "Isolation ('tell no one')",
            "Refundable-deposit lie",
            "Largest amount you have ever sent",
        ],
        "baseline_note": "Nothing in your baseline resembles a payment like this.",
        "value_note": "₹85,000 is roughly your entire visible balance.",
        "reversibility_note": "Completely irreversible the moment it is approved.",
        "trust_note": "Unverified handle pretending to be a government body: no trust.",
        "verify_channel": "National cybercrime helpline: 1930",
        "verify_step": "Government agencies never take UPI deposits. Report on 1930 instead.",
        "lesson": "Police, courts and tax offices never collect money by UPI or gift cards.",
    },
]


def _score(raw: dict) -> int:
    return round(
        raw["manipulation"] * 0.30
        + raw["baseline_mismatch"] * 0.20
        + raw["value"] * 0.20
        + raw["irreversibility"] * 0.15
        + (100 - raw["channel_trust"]) * 0.15
    )


def _level(score: int) -> int:
    if score < 20:
        return 1
    if score < 40:
        return 2
    if score < 60:
        return 3
    if score < 80:
        return 4
    return 5


def _build() -> list[Scenario]:
    built: list[Scenario] = []
    for raw in RAW_SCENARIOS:
        score = _score(raw)
        built.append({**raw, "risk_score": score, "level": _level(score)})
    return built


SCENARIOS: list[Scenario] = _build()

EMPTY_SCENARIO: Scenario = {
    "id": "",
    "channel": "",
    "name": "",
    "hint": "",
    "sender": "",
    "initials": "",
    "handle": "",
    "body": "",
    "time": "",
    "amount": "—",
    "manipulation": 0,
    "baseline_mismatch": 0,
    "value": 0,
    "irreversibility": 0,
    "channel_trust": 100,
    "risk_score": 0,
    "level": 0,
    "headline": "",
    "reason": "",
    "signals": [],
    "baseline_note": "",
    "value_note": "",
    "reversibility_note": "",
    "trust_note": "",
    "verify_channel": "",
    "verify_step": "",
    "lesson": "",
}


class GuardianState(rx.State):
    """Deterministic simulated risk scoring and graduated interventions."""

    scenarios: list[Scenario] = SCENARIOS

    injected_ids: list[str] = []
    active_id: str = ""
    overlay_open: bool = False
    outcomes: dict[str, str] = {}
    events: list[GuardianEvent] = []

    generation: int = 0
    cooldown_left: int = 0
    verify_ack: bool = False
    override_text: str = ""
    contact_notified: bool = False
    notified_contact: str = ""

    def _find(self, scenario_id: str) -> Scenario:
        for s in self.scenarios:
            if s["id"] == scenario_id:
                return s
        return EMPTY_SCENARIO

    def _by_channel(self, channel: str) -> list[Scenario]:
        return [
            s
            for s in self.scenarios
            if s["channel"] == channel and s["id"] in self.injected_ids
        ]

    @rx.var
    def active(self) -> Scenario:
        return self._find(self.active_id)

    @rx.var
    def messages_scenarios(self) -> list[Scenario]:
        return self._by_channel("messages")

    @rx.var
    def browser_scenarios(self) -> list[Scenario]:
        return self._by_channel("browser")

    @rx.var
    def pay_scenarios(self) -> list[Scenario]:
        return self._by_channel("pay")

    @rx.var
    def calls_scenarios(self) -> list[Scenario]:
        return self._by_channel("calls")

    @rx.var
    def scan_scenarios(self) -> list[Scenario]:
        return self._by_channel("scan")

    @rx.var
    def quiet_records(self) -> int:
        return len([e for e in self.events if e["level"] <= 2])

    @rx.var
    def serious_records(self) -> int:
        return len([e for e in self.events if e["level"] >= 3])

    @rx.var
    def strip_label(self) -> str:
        if self.overlay_open:
            return "Intervention open"
        if self.serious_records > 0:
            return f"{self.serious_records} risk event(s) handled"
        if self.quiet_records > 0:
            return f"{self.quiet_records} quiet note(s) recorded"
        return "All quiet"

    @rx.var
    def has_focus(self) -> bool:
        return self.active_id != ""

    @rx.var
    def focus(self) -> Scenario:
        return self._find(self.active_id)

    @rx.var
    def focus_outcome(self) -> str:
        return self.outcomes.get(self.active_id, "awaiting your decision")

    @rx.var
    def focus_trust_gap(self) -> int:
        return 100 - self.focus["channel_trust"]

    @rx.var
    def timeline(self) -> list[GuardianEvent]:
        return list(reversed(self.events))

    @rx.var
    def lessons(self) -> list[Lesson]:
        seen: set[str] = set()
        out: list[Lesson] = []
        for event in reversed(self.events):
            lesson = event["lesson"]
            if not lesson or lesson in seen:
                continue
            seen.add(lesson)
            out.append(
                {
                    "scenario": event["scenario"],
                    "lesson": lesson,
                    "outcome": event["outcome"],
                }
            )
        return out

    @rx.var
    def alert_mode(self) -> bool:
        return self.overlay_open

    @rx.var
    def cooldown_done(self) -> bool:
        return self.cooldown_left == 0

    @rx.var
    def cooldown_label(self) -> str:
        return f"{self.cooldown_left}s"

    @rx.var
    def can_continue(self) -> bool:
        return self.cooldown_left == 0 and self.verify_ack

    @rx.var
    def override_ok(self) -> bool:
        return self.override_text.strip().upper() == OVERRIDE_PHRASE

    @rx.var
    def override_phrase(self) -> str:
        return OVERRIDE_PHRASE

    def _log(self, scenario: Scenario, outcome: str):
        self.events.append(
            {
                "id": f"{scenario['id']}-{len(self.events)}",
                "scenario": scenario["name"],
                "channel": scenario["channel"],
                "level": scenario["level"],
                "score": scenario["risk_score"],
                "outcome": outcome,
                "time": datetime.now().strftime("%H:%M:%S"),
                "lesson": scenario["lesson"],
                "headline": scenario["headline"],
            }
        )

    def _reset_intervention(self):
        self.generation += 1
        self.cooldown_left = 0
        self.verify_ack = False
        self.override_text = ""
        self.contact_notified = False
        self.notified_contact = ""

    @rx.event
    async def check_payment(self, form: dict):
        from app.check import payment
        from app.states.onboarding_state import OnboardingState

        baseline = await self.get_state(OnboardingState)
        try:
            example = payment(form, baseline.typical_amount)
        except ValueError as error:
            return rx.toast(str(error))
        score = _score(example)
        self.scenarios = [*SCENARIOS, {**example, "risk_score": score, "level": _level(score)}]
        return GuardianState.launch("custom")

    @rx.event
    async def launch(self, scenario_id: str):
        from app.states.device_state import DeviceState
        from app.states.firewall_state import FirewallState

        scenario = self._find(scenario_id)
        if scenario["id"] == "":
            return
        if scenario_id not in self.injected_ids:
            self.injected_ids.append(scenario_id)
        from app.states.workspace_state import WorkspaceState

        workspace = await self.get_state(WorkspaceState)
        workspace.active_section = "device"
        device = await self.get_state(DeviceState)
        device.active_tab = scenario["channel"]
        self._reset_intervention()
        self.active_id = scenario_id
        self.outcomes.pop(scenario_id, None)
        firewall = await self.get_state(FirewallState)
        firewall._begin_scan(dict(scenario))
        yield FirewallState.run_scan(firewall.scan_generation)
        yield rx.call_script("requestAnimationFrame(() => document.getElementById('pause-phone')?.scrollIntoView({block: 'center'}))")
        if scenario["level"] == 1:
            self.overlay_open = False
            self._log(scenario, "recorded silently")
            return
        if scenario["level"] == 2:
            self.overlay_open = False
            self._log(scenario, "flagged with a badge")
            return
        self.overlay_open = True
        self._log(scenario, "intervention shown")
        if scenario["level"] == 4:
            self.cooldown_left = COOLDOWN_SECONDS
            yield GuardianState.run_cooldown(self.generation)

    @rx.event
    def open_scenario(self, scenario_id: str):
        if scenario_id in self.injected_ids and self._find(scenario_id)["level"] >= 3:
            return GuardianState.launch(scenario_id)

    @rx.event(background=True)
    async def run_cooldown(self, generation: int):
        while True:
            await asyncio.sleep(1)
            async with self:
                if self.generation != generation or self.cooldown_left <= 0:
                    return
                self.cooldown_left -= 1
                if self.generation != generation or self.cooldown_left <= 0:
                    return

    @rx.event
    def toggle_verify_ack(self):
        self.verify_ack = not self.verify_ack

    @rx.event
    def set_override_text(self, value: str):
        self.override_text = value

    @rx.event
    async def stop_now(self):
        from app.states.firewall_state import FirewallState

        if not self.overlay_open:
            return
        scenario = self.active
        firewall = await self.get_state(FirewallState)
        firewall._resolve("stopped", True)
        self.outcomes[scenario["id"]] = "stopped"
        self._log(scenario, "stopped by you")
        self.overlay_open = False
        self._reset_intervention()
        return rx.toast(
            "Stopped. No payment was made.",
            duration=4000,
            close_button=True,
        )

    @rx.event
    async def continue_anyway(self):
        from app.states.firewall_state import FirewallState

        scenario = self.active
        if not self.overlay_open or scenario["level"] not in (3, 4):
            return
        if scenario["level"] == 4 and not self.can_continue:
            return
        firewall = await self.get_state(FirewallState)
        firewall._resolve("continued", True)
        self.outcomes[scenario["id"]] = "continued"
        self._log(scenario, "continued after warning")
        self.overlay_open = False
        self._reset_intervention()
        return rx.toast(
            "Continued. Pause recorded your decision in this demo.",
            duration=4000,
            close_button=True,
        )

    @rx.event
    async def confirm_override(self):
        from app.states.firewall_state import FirewallState

        if not self.overlay_open or self.active["level"] != 5 or not self.override_ok:
            return
        scenario = self.active
        firewall = await self.get_state(FirewallState)
        firewall._resolve("overridden", True)
        self.outcomes[scenario["id"]] = "overridden"
        self._log(scenario, "hard block overridden")
        self.overlay_open = False
        self._reset_intervention()
        return rx.toast(
            "Block overridden. This decision stays in this demo.",
            duration=4000,
            close_button=True,
        )

    @rx.event
    async def notify_contact(self):
        from app.states.trusted_circle_state import TrustedCircleState

        if not self.overlay_open or self.contact_notified:
            return
        scenario = self.active
        circle = await self.get_state(TrustedCircleState)
        name = circle._record(
            scenario["name"], scenario["headline"], scenario["amount"]
        )
        if name == "":
            return rx.toast(
                "Add someone to your Trusted Circle first.",
                duration=4000,
                close_button=True,
            )
        self.contact_notified = True
        self.notified_contact = name
        self.outcomes[scenario["id"]] = "escalated"
        self._log(scenario, "trusted contact asked")
        return rx.toast(
            f"Signals shared with {name} (simulated).",
            duration=4000,
            close_button=True,
        )

    @rx.event
    def dismiss(self):
        if not self.overlay_open:
            return
        scenario = self.active
        self.outcomes[scenario["id"]] = "left open"
        self.overlay_open = False
        self._reset_intervention()

    @rx.event
    async def clear_demo(self):
        from app.states.firewall_state import FirewallState

        self.scenarios = list(SCENARIOS)
        self.injected_ids = []
        self.active_id = ""
        self.overlay_open = False
        self.outcomes = {}
        self.events = []
        self._reset_intervention()
        return FirewallState.reset_firewall
