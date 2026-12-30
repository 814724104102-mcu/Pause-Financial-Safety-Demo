import asyncio
from datetime import datetime
from typing import TypedDict

import reflex as rx


class FirewallLayer(TypedDict):
    """One inspection layer of the simulated cognitive firewall."""

    id: str
    name: str
    note: str
    status: str


class Packet(TypedDict):
    """A single line of simulated traffic the firewall has inspected."""

    id: str
    label: str
    detail: str
    channel: str
    verdict: str
    time: str
    score: int


LAYER_ORDER: list[tuple[str, str, str]] = [
    ("channel", "Channel trust", "Sender reputation and channel verification"),
    (
        "language",
        "Language & pressure",
        "Urgency, secrecy and authority phrasing",
    ),
    ("baseline", "Baseline match", "Compared against your seeded habits"),
    ("value", "Value & velocity", "Amount weighed against typical spend"),
    ("reversal", "Reversibility gate", "Can this money be recovered later?"),
]

BENIGN_TRAFFIC: list[tuple[str, str, str]] = [
    ("shopmart.in", "Order #4412 out for delivery", "messages"),
    ("OkBank", "₹240 debited · Metro card top-up", "pay"),
    ("news.daily", "Morning briefing loaded", "browser"),
    ("Priya (daughter)", "Incoming call · saved contact", "calls"),
    ("Cafe Verde", "Merchant QR · ₹180 · verified payee", "scan"),
    ("weather.gov.in", "Local forecast refreshed", "browser"),
]


def _base_layers() -> list[FirewallLayer]:
    return [
        {"id": key, "name": name, "note": note, "status": "clear"}
        for key, name, note in LAYER_ORDER
    ]


def _status_for(value: int) -> str:
    if value >= 70:
        return "alert"
    if value >= 35:
        return "watch"
    return "clear"


class FirewallState(rx.State):
    """Real-time visualisation of the local cognitive firewall. No networking."""

    mode: str = "idle"
    layers: list[FirewallLayer] = _base_layers()
    packets: list[Packet] = []
    pending: dict[str, int] = {
        "channel": 0,
        "language": 0,
        "baseline": 0,
        "value": 0,
        "reversal": 0,
        "level": 0,
        "score": 0,
    }
    active_name: str = ""
    active_headline: str = ""
    scan_pct: int = 0
    inspected: int = 0
    allowed: int = 0
    held: int = 0
    blocked: int = 0
    seq: int = 0
    heartbeat_on: bool = False
    heartbeat_generation: int = 0

    @rx.var
    def scanning(self) -> bool:
        return self.mode == "scanning"

    @rx.var
    def serious(self) -> bool:
        return self.mode in ("held", "blocked")

    @rx.var
    def tone(self) -> str:
        if self.mode == "blocked":
            return "red"
        if self.mode in ("held", "flagged"):
            return "amber"
        return "teal"

    @rx.var
    def status_note(self) -> str:
        if self.mode == "scanning":
            return f"Inspecting {self.active_name} across five layers."
        if self.mode == "blocked":
            return f"{self.active_name} was stopped before it could leave your device."
        if self.mode == "held":
            return f"{self.active_name} is held while you verify on a channel you trust."
        if self.mode == "flagged":
            return (
                f"{self.active_name} was marked quietly — nothing is blocked."
            )
        return "Everyday traffic matches your baseline. Nothing needs your attention."

    @rx.var
    def layers_cleared(self) -> int:
        return len(
            [layer for layer in self.layers if layer["status"] == "clear"]
        )

    @rx.var
    def has_traffic(self) -> bool:
        return len(self.packets) > 0

    def _push(self, packet: Packet):
        self.packets = [packet, *self.packets][:7]

    scan_generation: int = 0
    active_packet: str = ""

    def _patch_active(self, verdict: str):
        self.packets = [
            {**packet, "verdict": verdict} if packet["id"] == self.active_packet else packet
            for packet in self.packets
        ]

    def _begin_scan(self, scenario: dict):
        if self.mode == "scanning":
            self._finalise()
        self.scan_generation += 1
        self.seq += 1
        self.active_packet = f"pkt-{self.seq}"
        self.active_name = scenario["name"]
        self.active_headline = scenario["headline"]
        self.mode = "scanning"
        self.scan_pct = 0
        self.layers = [
            {**layer, "status": "checking"} for layer in _base_layers()
        ]
        self.pending = {
            "channel": 100 - int(scenario["channel_trust"]),
            "language": int(scenario["manipulation"]),
            "baseline": int(scenario["baseline_mismatch"]),
            "value": int(scenario["value"]),
            "reversal": int(scenario["irreversibility"]),
            "level": int(scenario["level"]),
            "score": int(scenario["risk_score"]),
        }
        self.inspected += 1
        self._push(
            {
                "id": f"pkt-{self.seq}",
                "label": scenario["sender"],
                "detail": scenario["body"][:88],
                "channel": scenario["channel"],
                "verdict": "inspecting",
                "time": datetime.now().strftime("%H:%M:%S"),
                "score": int(scenario["risk_score"]),
            }
        )

    def _finalise(self):
        level = self.pending.get("level", 0)
        self.scan_pct = 100
        if level >= 5:
            self.mode = "blocked"
            self.blocked += 1
            self._patch_active("blocked")
        elif level >= 3:
            self.mode = "held"
            self.held += 1
            self._patch_active("held")
        elif level == 2:
            self.mode = "flagged"
            self.held += 1
            self._patch_active("flagged")
        else:
            self.mode = "idle"
            self.allowed += 1
            self._patch_active("allowed")

    @rx.event(background=True)
    async def run_scan(self, generation: int):
        for index, (key, _name, _note) in enumerate(LAYER_ORDER):
            await asyncio.sleep(0.45)
            async with self:
                if generation != self.scan_generation or self.mode != "scanning":
                    return
                status = _status_for(self.pending.get(key, 0))
                rows = list(self.layers)
                rows[index] = {**rows[index], "status": status}
                self.layers = rows
                self.scan_pct = (index + 1) * 20
        await asyncio.sleep(0.35)
        async with self:
            if generation != self.scan_generation or self.mode != "scanning":
                return
            self._finalise()

    @rx.event(background=True)
    async def start_heartbeat(self):
        async with self:
            if self.heartbeat_on:
                return
            self.heartbeat_on = True
            generation = self.heartbeat_generation
        tick = 0
        while True:
            await asyncio.sleep(6)
            async with self:
                if generation != self.heartbeat_generation:
                    return
                if self.mode == "scanning":
                    continue
                label, detail, channel = BENIGN_TRAFFIC[
                    tick % len(BENIGN_TRAFFIC)
                ]
                self.seq += 1
                self.inspected += 1
                self.allowed += 1
                self._push(
                    {
                        "id": f"pkt-{self.seq}",
                        "label": label,
                        "detail": detail,
                        "channel": channel,
                        "verdict": "allowed",
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "score": 4,
                    }
                )
            tick += 1

    @rx.event
    def stop_heartbeat(self):
        self.heartbeat_on = False
        self.heartbeat_generation += 1

    def _resolve(self, verdict: str, calm: bool):
        if self.mode == "scanning":
            self._finalise()
        self._patch_active(verdict)
        if calm:
            self.mode = "idle"
            self.active_name = ""
            self.active_headline = ""
            self.scan_pct = 0
            self.layers = _base_layers()

    @rx.event
    def reset_firewall(self):
        self.scan_generation += 1
        self.active_packet = ""
        self.mode = "idle"
        self.layers = _base_layers()
        self.packets = []
        self.pending = {
            "channel": 0,
            "language": 0,
            "baseline": 0,
            "value": 0,
            "reversal": 0,
            "level": 0,
            "score": 0,
        }
        self.active_name = ""
        self.active_headline = ""
        self.scan_pct = 0
        self.inspected = 0
        self.allowed = 0
        self.held = 0
        self.blocked = 0
        self.seq = 0
