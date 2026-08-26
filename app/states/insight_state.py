import reflex as rx


class InsightState(rx.State):
    """Local UI state for the Guardian Brain and Protection Timeline panels."""

    panel_open: bool = False
    view: str = "brain"

    @rx.event
    def toggle_panel(self):
        self.panel_open = not self.panel_open

    @rx.event
    def show_view(self, view: str):
        self.view = view
        self.panel_open = True

    @rx.var
    def brain_active(self) -> bool:
        return self.view == "brain"

    @rx.var
    def timeline_active(self) -> bool:
        return self.view == "timeline"
