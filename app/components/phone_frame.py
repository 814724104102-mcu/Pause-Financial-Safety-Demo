import reflex as rx

from app.components.device_screens import device_screen
from app.components.guardian_overlay import guardian_overlay
from app.states.device_state import DeviceState, NavTab
from app.states.firewall_state import FirewallState
from app.states.guardian_state import GuardianState


def status_bar() -> rx.Component:
    return rx.el.div(
        rx.el.span("9:41", class_name="text-[11px] font-semibold text-white"),
        rx.el.div(
            rx.icon("signal", class_name="h-3 w-3 text-indigo-100/70"),
            rx.icon("wifi", class_name="h-3 w-3 text-indigo-100/70"),
            rx.icon(
                "battery-full", class_name="h-3.5 w-3.5 text-indigo-100/70"
            ),
            class_name="flex items-center gap-1.5",
        ),
        class_name="flex items-center justify-between px-6 pt-3 pb-1",
    )


def guardian_strip() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                class_name=rx.cond(
                    GuardianState.alert_mode,
                    "h-2 w-2 rounded-full bg-amber-300 animate-pulse",
                    "h-2 w-2 rounded-full bg-teal-300 animate-pulse",
                )
            ),
            rx.el.span(
                "Pause guardian active",
                class_name=rx.cond(
                    GuardianState.alert_mode,
                    "text-[11px] font-semibold text-amber-200",
                    "text-[11px] font-semibold text-teal-200",
                ),
            ),
            class_name="flex items-center gap-2",
        ),
        rx.el.span(
            GuardianState.strip_label,
            class_name="text-[11px] font-medium text-indigo-200/50",
        ),
        class_name=rx.cond(
            GuardianState.alert_mode,
            "mx-4 mb-3 flex items-center justify-between rounded-xl border border-amber-300/20 bg-amber-300/[0.07] px-3 py-2 transition-colors duration-500",
            "mx-4 mb-3 flex items-center justify-between rounded-xl border border-teal-300/15 bg-teal-400/[0.06] px-3 py-2 transition-colors duration-500",
        ),
    )


def app_header() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                DeviceState.active_label,
                class_name="text-lg font-semibold text-white",
            ),
            rx.cond(
                DeviceState.active_tab == "messages",
                rx.el.p(
                    f"{DeviceState.unread_count} unread",
                    class_name="text-[11px] font-medium text-indigo-200/50",
                ),
                rx.el.p(
                    "Up to date",
                    class_name="text-[11px] font-medium text-indigo-200/50",
                ),
            ),
        ),
        rx.el.div(
            rx.icon("user-round", class_name="h-4 w-4 text-indigo-100/70"),
            class_name="flex h-9 w-9 items-center justify-center rounded-full border border-white/10 bg-white/5",
        ),
        class_name="flex items-center justify-between px-5 pt-2 pb-3",
    )


def tab_button(tab: NavTab, **props) -> rx.Component:
    return rx.el.button(
        rx.icon(
            tab["icon"],
            class_name=rx.cond(
                DeviceState.active_tab == tab["key"],
                "h-[18px] w-[18px] text-teal-300",
                "h-[18px] w-[18px] text-indigo-200/45",
            ),
        ),
        rx.el.span(
            tab["label"],
            class_name=rx.cond(
                DeviceState.active_tab == tab["key"],
                "text-[10px] font-semibold text-teal-200",
                "text-[10px] font-medium text-indigo-200/45",
            ),
        ),
        on_click=DeviceState.set_tab(tab["key"]),
        class_name=rx.cond(
            DeviceState.active_tab == tab["key"],
            "flex flex-1 flex-col items-center gap-1 rounded-xl bg-teal-400/10 py-2 transition-all duration-200 cursor-pointer",
            "flex flex-1 flex-col items-center gap-1 rounded-xl py-2 transition-all duration-200 cursor-pointer hover:bg-white/5",
        ),
        **props,
    )


def tab_bar() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.foreach(DeviceState.tabs, lambda t: tab_button(t, key=t["key"])),
            class_name="flex items-stretch gap-1",
        ),
        rx.el.div(class_name="mx-auto mt-3 h-1 w-28 rounded-full bg-white/20"),
        class_name="border-t border-white/[0.07] bg-[#0A0F1F]/80 px-3 pt-2 pb-3 backdrop-blur",
    )


def firewall_scan_overlay() -> rx.Component:
    return rx.cond(
        FirewallState.scanning,
        rx.el.div(
            rx.el.div(
                class_name="pause-scanline absolute left-0 right-0 top-0 h-24 bg-gradient-to-b from-transparent via-teal-300/15 to-transparent"
            ),
            class_name="pointer-events-none absolute inset-0 z-20 overflow-hidden rounded-[2.5rem]",
        ),
        rx.fragment(),
    )


def firewall_halo() -> rx.Component:
    return rx.el.div(
        class_name=rx.match(
            FirewallState.tone,
            (
                "red",
                "pause-halo pointer-events-none absolute -inset-6 rounded-[3.5rem] bg-red-400/20 blur-2xl transition-colors duration-700",
            ),
            (
                "amber",
                "pause-halo pointer-events-none absolute -inset-6 rounded-[3.5rem] bg-amber-300/20 blur-2xl transition-colors duration-700",
            ),
            "pause-halo pointer-events-none absolute -inset-6 rounded-[3.5rem] bg-teal-400/15 blur-2xl transition-colors duration-700",
        )
    )


def phone_frame() -> rx.Component:
    return rx.el.div(
        firewall_halo(),
        rx.el.div(
            rx.el.div(
                class_name="absolute left-1/2 top-2 h-5 w-24 -translate-x-1/2 rounded-full bg-black/80"
            ),
            status_bar(),
            app_header(),
            guardian_strip(),
            device_screen(),
            tab_bar(),
            guardian_overlay(),
            firewall_scan_overlay(),
            class_name=rx.match(
                FirewallState.tone,
                (
                    "red",
                    "relative flex h-[720px] w-full max-w-[380px] flex-col overflow-hidden rounded-[2.5rem] border border-red-400/30 bg-[#0B1020] transition-colors duration-700",
                ),
                (
                    "amber",
                    "relative flex h-[720px] w-full max-w-[380px] flex-col overflow-hidden rounded-[2.5rem] border border-amber-300/30 bg-[#0B1020] transition-colors duration-700",
                ),
                "relative flex h-[720px] w-full max-w-[380px] flex-col overflow-hidden rounded-[2.5rem] border border-white/10 bg-[#0B1020] transition-colors duration-700",
            ),
        ),
        id="pause-phone",
        class_name="relative rounded-[3rem] border border-white/10 bg-gradient-to-b from-white/10 to-white/[0.02] p-3",
    )
