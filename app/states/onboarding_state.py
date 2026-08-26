import reflex as rx


class OnboardingState(rx.State):
    """Holds the 10-second onboarding answers that seed the behavioural baseline."""

    step: int = 0
    completed: bool = False

    amount_options: list[str] = [
        "Under ₹500",
        "₹500 – ₹2,000",
        "₹2,000 – ₹10,000",
        "Above ₹10,000",
    ]
    frequency_options: list[str] = [
        "Rarely",
        "A few times a month",
        "Weekly",
        "Almost daily",
    ]
    channel_options: list[str] = [
        "UPI / Pay",
        "Messages",
        "Browser",
        "Calls",
        "QR Scan",
    ]
    time_options: list[str] = [
        "Early morning",
        "Daytime",
        "Evening",
        "Late night",
    ]

    typical_amount: str = ""
    shopping_frequency: str = ""
    preferred_channels: list[str] = []
    active_times: list[str] = []

    step_titles: list[str] = [
        "What does a typical payment look like for you?",
        "How often do you shop or pay online?",
        "Which apps do you normally use for money?",
        "When are you usually active?",
    ]
    step_hints: list[str] = [
        "This sets the amount range Pause treats as ordinary for you.",
        "Frequency tells Pause how novel a new request really is.",
        "Pick every channel you use — anything else becomes low-trust.",
        "Activity outside these hours raises the novelty signal.",
    ]

    @rx.var
    def total_steps(self) -> int:
        return 4

    @rx.var
    def progress_pct(self) -> int:
        return int((self.step / 4) * 100)

    @rx.var
    def current_title(self) -> str:
        return self.step_titles[min(self.step, 3)]

    @rx.var
    def current_hint(self) -> str:
        return self.step_hints[min(self.step, 3)]

    @rx.var
    def can_advance(self) -> bool:
        if self.step == 0:
            return self.typical_amount != ""
        if self.step == 1:
            return self.shopping_frequency != ""
        if self.step == 2:
            return len(self.preferred_channels) > 0
        return len(self.active_times) > 0

    @rx.var
    def channels_label(self) -> str:
        return (
            ", ".join(self.preferred_channels)
            if self.preferred_channels
            else "—"
        )

    @rx.var
    def times_label(self) -> str:
        return ", ".join(self.active_times) if self.active_times else "—"

    @rx.event
    def pick_amount(self, value: str):
        self.typical_amount = value

    @rx.event
    def pick_frequency(self, value: str):
        self.shopping_frequency = value

    @rx.event
    def toggle_channel(self, value: str):
        if value in self.preferred_channels:
            self.preferred_channels.remove(value)
        else:
            self.preferred_channels.append(value)

    @rx.event
    def toggle_time(self, value: str):
        if value in self.active_times:
            self.active_times.remove(value)
        else:
            self.active_times.append(value)

    @rx.event
    def next_step(self):
        if self.step < 3:
            self.step += 1
        else:
            self.completed = True

    @rx.event
    def prev_step(self):
        if self.step > 0:
            self.step -= 1

    @rx.event
    def skip(self):
        self.typical_amount = self.typical_amount or "₹500 – ₹2,000"
        self.shopping_frequency = (
            self.shopping_frequency or "A few times a month"
        )
        if not self.preferred_channels:
            self.preferred_channels = ["UPI / Pay", "Messages"]
        if not self.active_times:
            self.active_times = ["Daytime", "Evening"]
        self.completed = True

    @rx.event
    def restart(self):
        self.step = 0
        self.completed = False
        self.typical_amount = ""
        self.shopping_frequency = ""
        self.preferred_channels = []
        self.active_times = []
