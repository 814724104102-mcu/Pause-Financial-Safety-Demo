import reflex as rx


class WorkspaceState(rx.State):
    """Controls the post-onboarding product workspace section."""

    active_section: str = "device"

    @rx.event
    def set_section(self, section: str):
        self.active_section = section

    @rx.var
    def device_active(self) -> bool:
        return self.active_section == "device"

    @rx.var
    def firewall_active(self) -> bool:
        return self.active_section == "firewall"

    @rx.var
    def brain_active(self) -> bool:
        return self.active_section == "brain"

    @rx.var
    def circle_active(self) -> bool:
        return self.active_section == "circle"

    @rx.var
    def baseline_active(self) -> bool:
        return self.active_section == "baseline"
