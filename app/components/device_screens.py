import reflex as rx

from app.states.device_state import (
    CallItem,
    HistoryItem,
    Message,
    Payment,
    ScanItem,
)
from app.states.device_state import DeviceState
from app.components.scenario_rows import scam_section
from app.states.guardian_state import GuardianState

ROW = "w-full rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4 transition-colors duration-200 hover:bg-white/[0.06]"


def screen_header(title: str, subtitle: str, icon: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-4 w-4 text-teal-300"),
            class_name="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-400/10 border border-teal-300/20",
        ),
        rx.el.div(
            rx.el.p(title, class_name="text-sm font-semibold text-white"),
            rx.el.p(
                subtitle, class_name="text-xs font-medium text-indigo-200/50"
            ),
        ),
        class_name="flex items-center gap-3 px-1 pb-3",
    )


def message_row(item: Message, **props) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.span(
                item["initials"],
                class_name="text-xs font-semibold text-teal-100",
            ),
            class_name="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-indigo-400/15 border border-white/10",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    item["sender"],
                    class_name="text-sm font-semibold text-white truncate",
                ),
                rx.el.p(
                    item["time"],
                    class_name="text-[11px] font-medium text-indigo-200/40 shrink-0",
                ),
                class_name="flex items-center justify-between gap-3",
            ),
            rx.el.p(
                item["preview"],
                class_name="mt-1 text-xs font-medium text-indigo-100/60 text-left line-clamp-2",
            ),
            class_name="flex-1 min-w-0",
        ),
        rx.cond(
            item["unread"],
            rx.el.div(class_name="h-2 w-2 shrink-0 rounded-full bg-teal-300"),
            rx.el.div(
                class_name="h-2 w-2 shrink-0 rounded-full bg-transparent"
            ),
        ),
        on_click=DeviceState.open_message(item["id"]),
        class_name=f"{ROW} flex items-center gap-3 text-left cursor-pointer",
        **props,
    )


def messages_screen() -> rx.Component:
    return rx.el.div(
        screen_header(
            "Inbox",
            "All senders recognised · baseline normal",
            "message-square",
        ),
        scam_section(
            GuardianState.messages_scenarios,
            "message-square-warning",
            "Incoming · under review",
        ),
        rx.el.div(
            rx.foreach(
                DeviceState.messages, lambda m: message_row(m, key=m["id"])
            ),
            class_name="flex flex-col gap-2",
        ),
    )


def history_row(item: HistoryItem, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(item["icon"], class_name="h-4 w-4 text-indigo-200/70"),
            class_name="flex h-9 w-9 items-center justify-center rounded-xl bg-white/5 border border-white/10",
        ),
        rx.el.div(
            rx.el.p(
                item["title"],
                class_name="text-sm font-semibold text-white truncate",
            ),
            rx.el.p(
                item["domain"],
                class_name="text-xs font-medium text-indigo-200/50",
            ),
            class_name="flex-1 min-w-0",
        ),
        rx.el.p(
            item["time"],
            class_name="text-[11px] font-medium text-indigo-200/40",
        ),
        class_name=f"{ROW} flex items-center gap-3",
        **props,
    )


def browser_screen() -> rx.Component:
    return rx.el.div(
        screen_header("Browser", "Recent tabs and history", "globe"),
        rx.el.div(
            rx.icon("search", class_name="h-4 w-4 text-indigo-200/40"),
            rx.el.span(
                "Search or type a link",
                class_name="text-xs font-medium text-indigo-200/40",
            ),
            rx.el.div(
                rx.icon("lock", class_name="h-3 w-3 text-teal-300"),
                rx.el.span(
                    "Secure",
                    class_name="text-[10px] font-semibold text-teal-200",
                ),
                class_name="ml-auto flex items-center gap-1 rounded-full bg-teal-400/10 px-2 py-1 w-fit",
            ),
            class_name="mb-3 flex items-center gap-2 rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3",
        ),
        scam_section(
            GuardianState.browser_scenarios,
            "globe-lock",
            "Open tab · under review",
        ),
        rx.el.div(
            rx.foreach(
                DeviceState.history, lambda h: history_row(h, key=h["id"])
            ),
            class_name="flex flex-col gap-2",
        ),
    )


def payment_row(item: Payment, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.cond(
                item["direction"] == "in",
                rx.icon("arrow-down-left", class_name="h-4 w-4 text-teal-300"),
                rx.icon(
                    "arrow-up-right", class_name="h-4 w-4 text-indigo-200/70"
                ),
            ),
            class_name="flex h-9 w-9 items-center justify-center rounded-xl bg-white/5 border border-white/10",
        ),
        rx.el.div(
            rx.el.p(
                item["payee"],
                class_name="text-sm font-semibold text-white truncate",
            ),
            rx.el.p(
                item["handle"],
                class_name="text-xs font-medium text-indigo-200/50",
            ),
            class_name="flex-1 min-w-0",
        ),
        rx.el.div(
            rx.el.p(
                item["amount"],
                class_name=rx.cond(
                    item["direction"] == "in",
                    "text-sm font-semibold text-teal-300",
                    "text-sm font-semibold text-white",
                ),
            ),
            rx.el.p(
                item["time"],
                class_name="text-[11px] font-medium text-indigo-200/40",
            ),
            class_name="text-right shrink-0",
        ),
        class_name=f"{ROW} flex items-center gap-3",
        **props,
    )


def pay_screen() -> rx.Component:
    return rx.el.div(
        screen_header("Pay", "UPI · linked to OkBank ••4412", "indian-rupee"),
        rx.el.div(
            rx.el.p(
                "Available balance",
                class_name="text-xs font-medium text-indigo-200/50",
            ),
            rx.el.p(
                "₹18,420.65",
                class_name="mt-1 text-2xl font-semibold text-white",
            ),
            rx.el.div(
                rx.icon("shield-check", class_name="h-3.5 w-3.5 text-teal-300"),
                rx.el.span(
                    "Protected by Pause",
                    class_name="text-[11px] font-semibold text-teal-200",
                ),
                class_name="mt-3 flex items-center gap-1.5 rounded-full bg-teal-400/10 px-3 py-1 w-fit",
            ),
            class_name="mb-3 rounded-2xl border border-teal-300/15 bg-gradient-to-br from-indigo-500/15 to-teal-400/5 p-5",
        ),
        scam_section(
            GuardianState.pay_scenarios,
            "triangle-alert",
            "Pending request · under review",
        ),
        rx.el.p(
            "Recent activity",
            class_name="mb-2 px-1 text-[11px] font-semibold uppercase tracking-wider text-indigo-200/40",
        ),
        rx.el.div(
            rx.foreach(
                DeviceState.payments, lambda p: payment_row(p, key=p["id"])
            ),
            class_name="flex flex-col gap-2",
        ),
    )


def call_row(item: CallItem, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.match(
                item["kind"],
                (
                    "incoming",
                    rx.icon(
                        "phone_incoming", class_name="h-4 w-4 text-teal-300"
                    ),
                ),
                (
                    "outgoing",
                    rx.icon(
                        "phone_outgoing",
                        class_name="h-4 w-4 text-indigo-200/70",
                    ),
                ),
                rx.icon("phone_missed", class_name="h-4 w-4 text-amber-300/80"),
            ),
            class_name="flex h-9 w-9 items-center justify-center rounded-xl bg-white/5 border border-white/10",
        ),
        rx.el.div(
            rx.el.p(
                item["name"],
                class_name="text-sm font-semibold text-white truncate",
            ),
            rx.el.p(
                item["number"],
                class_name="text-xs font-medium text-indigo-200/50",
            ),
            class_name="flex-1 min-w-0",
        ),
        rx.el.div(
            rx.el.p(
                item["time"],
                class_name="text-[11px] font-medium text-indigo-200/50",
            ),
            rx.el.p(
                item["duration"],
                class_name="text-[11px] font-medium text-indigo-200/40",
            ),
            class_name="text-right shrink-0",
        ),
        class_name=f"{ROW} flex items-center gap-3",
        **props,
    )


def calls_screen() -> rx.Component:
    return rx.el.div(
        screen_header("Calls", "Recent call log", "phone"),
        scam_section(
            GuardianState.calls_scenarios,
            "phone-incoming",
            "Live call · under review",
        ),
        rx.el.div(
            rx.foreach(DeviceState.calls, lambda c: call_row(c, key=c["id"])),
            class_name="flex flex-col gap-2",
        ),
    )


def scan_row(item: ScanItem, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("qr-code", class_name="h-4 w-4 text-indigo-200/70"),
            class_name="flex h-9 w-9 items-center justify-center rounded-xl bg-white/5 border border-white/10",
        ),
        rx.el.div(
            rx.el.p(
                item["merchant"],
                class_name="text-sm font-semibold text-white truncate",
            ),
            rx.el.p(
                item["place"],
                class_name="text-xs font-medium text-indigo-200/50",
            ),
            class_name="flex-1 min-w-0",
        ),
        rx.el.div(
            rx.el.p(
                item["amount"], class_name="text-sm font-semibold text-white"
            ),
            rx.el.p(
                item["time"],
                class_name="text-[11px] font-medium text-indigo-200/40",
            ),
            class_name="text-right shrink-0",
        ),
        class_name=f"{ROW} flex items-center gap-3",
        **props,
    )


def scan_screen() -> rx.Component:
    return rx.el.div(
        screen_header("QR Scan", "Camera idle · nothing in frame", "scan-line"),
        rx.el.div(
            rx.el.div(
                rx.icon("scan-line", class_name="h-8 w-8 text-teal-300/70"),
                rx.el.p(
                    "Point at a QR code",
                    class_name="mt-3 text-xs font-medium text-indigo-200/60",
                ),
                class_name="flex flex-col items-center justify-center",
            ),
            class_name="mb-3 flex h-44 items-center justify-center rounded-2xl border border-dashed border-teal-300/25 bg-[#080D1C]",
        ),
        scam_section(
            GuardianState.scan_scenarios,
            "scan-line",
            "Scanned code · under review",
        ),
        rx.el.p(
            "Past scans",
            class_name="mb-2 px-1 text-[11px] font-semibold uppercase tracking-wider text-indigo-200/40",
        ),
        rx.el.div(
            rx.foreach(DeviceState.scans, lambda s: scan_row(s, key=s["id"])),
            class_name="flex flex-col gap-2",
        ),
    )


def device_screen() -> rx.Component:
    return rx.el.div(
        rx.match(
            DeviceState.active_tab,
            ("messages", messages_screen()),
            ("browser", browser_screen()),
            ("pay", pay_screen()),
            ("calls", calls_screen()),
            ("scan", scan_screen()),
            messages_screen(),
        ),
        class_name="flex-1 min-h-0 overflow-y-auto px-4 pb-4",
    )
