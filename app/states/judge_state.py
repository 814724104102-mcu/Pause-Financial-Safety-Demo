import reflex as rx


class JudgeState(rx.State):
    """Hidden Judge Control Deck: scenario shortcuts, reset and reasoning toggle."""

    deck_open: bool = False

    @rx.event
    def toggle_deck(self):
        self.deck_open = not self.deck_open

    @rx.event
    def close_deck(self):
        self.deck_open = False

    @rx.event
    async def set_reasoning(self, visible: bool):
        from app.states.insight_state import InsightState

        insight = await self.get_state(InsightState)
        insight.panel_open = visible

    @rx.event
    async def full_reset(self):
        from app.states.device_state import DeviceState
        from app.states.firewall_state import FirewallState
        from app.states.guardian_state import GuardianState
        from app.states.insight_state import InsightState
        from app.states.onboarding_state import OnboardingState
        from app.states.trusted_circle_state import TrustedCircleState

        from app.states.workspace_state import WorkspaceState
        workspace = await self.get_state(WorkspaceState)
        workspace.active_section = "device"
        guardian = await self.get_state(GuardianState)
        from app.states.guardian_state import SCENARIOS
        guardian.scenarios = list(SCENARIOS)
        guardian.generation += 1
        guardian.injected_ids = []
        guardian.active_id = ""
        guardian.overlay_open = False
        guardian.outcomes = {}
        guardian.events = []
        guardian.cooldown_left = 0
        guardian.verify_ack = False
        guardian.override_text = ""
        guardian.contact_notified = False
        guardian.notified_contact = ""

        circle = await self.get_state(TrustedCircleState)
        circle.contacts = [
            {
                "id": "c1",
                "name": "Priya (daughter)",
                "relation": "Daughter",
                "channel": "SMS",
                "initials": "PR",
            }
        ]
        circle.primary_id = "c1"
        circle.notifications = []

        insight = await self.get_state(InsightState)
        insight.panel_open = False
        insight.view = "brain"

        device = await self.get_state(DeviceState)
        device.active_tab = "messages"

        onboarding = await self.get_state(OnboardingState)
        onboarding.step = 0
        onboarding.completed = False
        onboarding.typical_amount = ""
        onboarding.shopping_frequency = ""
        onboarding.preferred_channels = []
        onboarding.active_times = []

        firewall = await self.get_state(FirewallState)
        firewall.mode = "idle"
        firewall.packets = []
        firewall.scan_pct = 0
        firewall.inspected = 0
        firewall.allowed = 0
        firewall.held = 0
        firewall.blocked = 0
        firewall.active_name = ""
        firewall.active_headline = ""
        firewall.seq = 0

        self.deck_open = False
        yield FirewallState.reset_firewall
        yield rx.toast(
            "Demo reset. Baseline, scenarios and Trusted Circle are back to the start.",
            duration=4000,
            close_button=True,
        )

    @rx.event
    async def skip_to_hub(self):
        from app.states.onboarding_state import OnboardingState

        onboarding = await self.get_state(OnboardingState)
        onboarding.typical_amount = onboarding.typical_amount or "₹500 – ₹2,000"
        onboarding.shopping_frequency = (
            onboarding.shopping_frequency or "A few times a month"
        )
        if not onboarding.preferred_channels:
            onboarding.preferred_channels = ["UPI / Pay", "Messages"]
        if not onboarding.active_times:
            onboarding.active_times = ["Daytime", "Evening"]
        onboarding.completed = True
