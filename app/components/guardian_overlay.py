import reflex as rx

from app.states.guardian_state import GuardianState
from app.states.trusted_circle_state import TrustedCircleState

CARD_TONE = rx.cond(
    GuardianState.active["level"] >= 5,
    "border-red-400/25 bg-[#0D0A14]",
    "border-amber-300/25 bg-[#0B1020]",
)
ACCENT_TEXT = rx.cond(
    GuardianState.active["level"] >= 5,
    "text-red-300",
    "text-amber-300",
)


def level_pill() -> rx.Component:
    return rx.el.div(
        rx.icon(
            rx.cond(
                GuardianState.active["level"] >= 5,
                "shield-alert",
                "shield-half",
            ),
            class_name=rx.cond(
                GuardianState.active["level"] >= 5,
                "h-3.5 w-3.5 text-red-300",
                "h-3.5 w-3.5 text-amber-300",
            ),
        ),
        rx.el.span(
            rx.match(
                GuardianState.active["level"],
                (3, "Level 3 · Explain and ask"),
                (4, "Level 4 · Cooldown and verify"),
                (5, "Level 5 · Hard block"),
                "Level 1 · Silent record",
            ),
            class_name=rx.cond(
                GuardianState.active["level"] >= 5,
                "text-[11px] font-semibold uppercase tracking-wider text-red-200",
                "text-[11px] font-semibold uppercase tracking-wider text-amber-200",
            ),
        ),
        class_name=rx.cond(
            GuardianState.active["level"] >= 5,
            "flex w-fit items-center gap-1.5 rounded-full border border-red-400/25 bg-red-400/10 px-2.5 py-1",
            "flex w-fit items-center gap-1.5 rounded-full border border-amber-300/25 bg-amber-300/10 px-2.5 py-1",
        ),
    )


def signal_chip(signal: rx.Var[str]) -> rx.Component:
    return rx.el.span(
        signal,
        class_name="w-fit rounded-full border border-white/10 bg-white/[0.05] px-2.5 py-1 text-[11px] font-medium text-indigo-100/80",
    )


def factor_row(label: str, icon: str, note: rx.Var[str]) -> rx.Component:
    return rx.el.div(
        rx.icon(icon, class_name="mt-0.5 h-3.5 w-3.5 shrink-0 text-teal-300"),
        rx.el.div(
            rx.el.p(
                label,
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.p(
                note,
                class_name="mt-0.5 text-xs font-medium leading-relaxed text-indigo-100/75",
            ),
            class_name="min-w-0",
        ),
        class_name="flex items-start gap-2.5",
    )


def risk_meter() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                "On-device risk score",
                class_name="text-[11px] font-medium text-indigo-200/60",
            ),
            rx.el.span(
                f"{GuardianState.active['risk_score']} / 100",
                class_name=rx.cond(
                    GuardianState.active["level"] >= 5,
                    "text-[11px] font-semibold text-red-200",
                    "text-[11px] font-semibold text-amber-200",
                ),
            ),
            class_name="flex items-center justify-between",
        ),
        rx.el.div(
            rx.el.div(
                class_name=rx.cond(
                    GuardianState.active["level"] >= 5,
                    "h-full rounded-full bg-red-400/80 transition-all duration-700",
                    "h-full rounded-full bg-amber-300/80 transition-all duration-700",
                ),
                style={"width": f"{GuardianState.active['risk_score']}%"},
            ),
            class_name="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10",
        ),
        class_name="mt-4",
    )


def stop_button() -> rx.Component:
    return rx.el.button(
        rx.icon("hand", class_name="h-4 w-4 text-[#0B1020]"),
        rx.el.span("Stop, I'll check first"),
        on_click=GuardianState.stop_now,
        class_name="flex flex-1 items-center justify-center gap-2 rounded-2xl bg-teal-300 px-4 py-3 text-sm font-semibold text-[#0B1020] transition-all duration-200 hover:bg-teal-200 cursor-pointer",
    )


def moderate_actions() -> rx.Component:
    return rx.el.div(
        stop_button(),
        rx.el.button(
            "Continue anyway",
            on_click=GuardianState.continue_anyway,
            class_name="rounded-2xl border border-white/10 px-4 py-3 text-sm font-medium text-indigo-200/70 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
        ),
        class_name="mt-5 flex items-center gap-3",
    )


def high_actions() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("timer", class_name="h-4 w-4 text-amber-300"),
                rx.el.p(
                    rx.cond(
                        GuardianState.cooldown_done,
                        "Cooldown finished — decide calmly now.",
                        f"Cooldown {GuardianState.cooldown_label} · nothing can be sent yet",
                    ),
                    class_name="text-xs font-semibold text-amber-100",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.div(
                rx.el.div(
                    class_name=rx.cond(
                        GuardianState.cooldown_done,
                        "h-full w-full rounded-full bg-teal-300 transition-all duration-1000",
                        "h-full w-1/3 rounded-full bg-amber-300/70 transition-all duration-1000",
                    ),
                ),
                class_name="mt-2 h-1 w-full overflow-hidden rounded-full bg-white/10",
            ),
            class_name="rounded-2xl border border-amber-300/20 bg-amber-300/[0.06] p-4",
        ),
        rx.el.div(
            rx.el.p(
                "Verify on an official channel",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.p(
                GuardianState.active["verify_channel"],
                class_name="mt-1 text-sm font-semibold text-white",
            ),
            rx.el.p(
                GuardianState.active["verify_step"],
                class_name="mt-1 text-xs font-medium leading-relaxed text-indigo-100/70",
            ),
            rx.el.button(
                rx.el.div(
                    rx.cond(
                        GuardianState.verify_ack,
                        rx.icon("check", class_name="h-3 w-3 text-[#0B1020]"),
                        rx.el.span(class_name="h-3 w-3"),
                    ),
                    class_name=rx.cond(
                        GuardianState.verify_ack,
                        "flex h-5 w-5 items-center justify-center rounded-md bg-teal-300",
                        "flex h-5 w-5 items-center justify-center rounded-md border border-white/20",
                    ),
                ),
                rx.el.span(
                    "I checked using that official channel",
                    class_name="text-xs font-medium text-indigo-100/80",
                ),
                on_click=GuardianState.toggle_verify_ack,
                class_name="mt-3 flex w-full items-center gap-2.5 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 text-left transition-colors duration-200 hover:bg-white/[0.06] cursor-pointer",
            ),
            class_name="mt-3 rounded-2xl border border-white/10 bg-white/[0.03] p-4",
        ),
        rx.el.div(
            stop_button(),
            rx.el.button(
                rx.cond(
                    GuardianState.can_continue,
                    "Continue anyway",
                    "Continue (locked)",
                ),
                on_click=GuardianState.continue_anyway,
                disabled=~GuardianState.can_continue,
                class_name=rx.cond(
                    GuardianState.can_continue,
                    "rounded-2xl border border-white/10 px-4 py-3 text-sm font-medium text-indigo-200/70 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
                    "rounded-2xl border border-white/[0.06] px-4 py-3 text-sm font-medium text-indigo-200/25 cursor-not-allowed",
                ),
            ),
            class_name="mt-4 flex items-center gap-3",
        ),
        class_name="mt-5",
    )


def critical_actions() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("lock", class_name="h-4 w-4 shrink-0 text-red-300"),
            rx.el.p(
                "This payment is blocked on your device. Nothing has been sent.",
                class_name="text-xs font-semibold text-red-100",
            ),
            class_name="flex items-center gap-2 rounded-2xl border border-red-400/25 bg-red-400/[0.08] p-4",
        ),
        rx.el.div(
            rx.el.p(
                "Ask someone you trust",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.cond(
                GuardianState.contact_notified,
                rx.el.div(
                    rx.icon(
                        "check-check",
                        class_name="h-4 w-4 shrink-0 text-teal-300",
                    ),
                    rx.el.p(
                        f"A summary of these signals was shared with {GuardianState.notified_contact}. "
                        "Wait for them before doing anything else.",
                        class_name="text-xs font-medium leading-relaxed text-teal-100/85",
                    ),
                    class_name="mt-2 flex items-start gap-2.5 rounded-xl border border-teal-300/20 bg-teal-400/[0.07] p-3",
                ),
                rx.el.button(
                    rx.icon("users-round", class_name="h-4 w-4 text-teal-200"),
                    rx.el.span(
                        f"Send these signals to {TrustedCircleState.primary_name}",
                        class_name="text-xs font-semibold text-teal-100",
                    ),
                    on_click=GuardianState.notify_contact,
                    class_name="mt-2 flex w-full items-center gap-2.5 rounded-xl border border-teal-300/20 bg-teal-400/[0.07] px-3 py-2.5 text-left transition-colors duration-200 hover:bg-teal-400/[0.12] cursor-pointer",
                ),
            ),
            class_name="mt-3 rounded-2xl border border-white/10 bg-white/[0.03] p-4",
        ),
        rx.el.div(
            rx.el.p(
                "If you are certain, type the phrase to override",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.p(
                GuardianState.override_phrase,
                class_name="mt-1 font-mono text-xs font-semibold tracking-widest text-red-200/80",
            ),
            rx.el.input(
                placeholder="Type the phrase exactly",
                default_value=GuardianState.override_text,
                on_change=GuardianState.set_override_text.debounce(250),
                class_name="mt-2 w-full rounded-xl border border-white/10 bg-[#080D1C] px-3 py-2.5 text-xs font-medium text-white placeholder:text-indigo-200/30 focus:border-red-400/50 focus:outline-hidden",
            ),
            rx.el.button(
                rx.cond(
                    GuardianState.override_ok,
                    "Override the block",
                    "Override locked",
                ),
                on_click=GuardianState.confirm_override,
                disabled=~GuardianState.override_ok,
                class_name=rx.cond(
                    GuardianState.override_ok,
                    "mt-3 w-full rounded-xl border border-red-400/40 bg-red-400/15 px-4 py-2.5 text-xs font-semibold text-red-100 transition-colors duration-200 hover:bg-red-400/25 cursor-pointer",
                    "mt-3 w-full rounded-xl border border-white/[0.06] px-4 py-2.5 text-xs font-semibold text-indigo-200/25 cursor-not-allowed",
                ),
            ),
            class_name="mt-3 rounded-2xl border border-white/10 bg-white/[0.02] p-4",
        ),
        rx.el.button(
            rx.icon("shield-check", class_name="h-4 w-4 text-[#0B1020]"),
            rx.el.span("Keep me protected, close this"),
            on_click=GuardianState.stop_now,
            class_name="mt-4 flex w-full items-center justify-center gap-2 rounded-2xl bg-teal-300 px-4 py-3 text-sm font-semibold text-[#0B1020] transition-all duration-200 hover:bg-teal-200 cursor-pointer",
        ),
        class_name="mt-5",
    )


def overlay_card() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(class_name="mx-auto h-1 w-12 rounded-full bg-white/15"),
            rx.el.div(
                level_pill(),
                rx.el.button(
                    rx.icon("x", class_name="h-4 w-4 text-indigo-200/50"),
                    on_click=GuardianState.dismiss,
                    class_name="rounded-full p-1.5 transition-colors duration-200 hover:bg-white/5 cursor-pointer",
                ),
                class_name="mt-4 flex items-start justify-between gap-3",
            ),
            rx.el.h3(
                GuardianState.active["headline"],
                class_name="mt-3 text-lg font-semibold leading-snug tracking-tight text-white",
            ),
            rx.el.p(
                GuardianState.active["reason"],
                class_name="mt-2 text-sm font-medium leading-relaxed text-indigo-100/70",
            ),
            rx.el.div(
                rx.el.p(
                    GuardianState.active["sender"],
                    class_name="text-xs font-semibold text-white",
                ),
                rx.el.p(
                    GuardianState.active["body"],
                    class_name="mt-1 text-[11px] font-medium leading-relaxed text-indigo-200/60",
                ),
                rx.el.div(
                    rx.el.span(
                        f"Amount: {GuardianState.active['amount']}",
                        class_name="text-[11px] font-semibold text-white",
                    ),
                    rx.el.span(
                        GuardianState.active["handle"],
                        class_name="text-[11px] font-medium text-indigo-200/45",
                    ),
                    class_name="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1",
                ),
                class_name="mt-4 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4",
            ),
            rx.el.div(
                rx.el.p(
                    "What Pause noticed",
                    class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
                ),
                rx.el.div(
                    rx.foreach(GuardianState.active["signals"], signal_chip),
                    class_name="mt-2 flex flex-wrap gap-2",
                ),
                risk_meter(),
                class_name="mt-3 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
            ),
            rx.el.div(
                factor_row(
                    "Baseline mismatch",
                    "activity",
                    GuardianState.active["baseline_note"],
                ),
                factor_row(
                    "Transaction value",
                    "wallet",
                    GuardianState.active["value_note"],
                ),
                factor_row(
                    "Reversibility",
                    "undo-2",
                    GuardianState.active["reversibility_note"],
                ),
                factor_row(
                    "Channel trust",
                    "radio-tower",
                    GuardianState.active["trust_note"],
                ),
                class_name="mt-3 flex flex-col gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
            ),
            rx.match(
                GuardianState.active["level"],
                (3, moderate_actions()),
                (4, high_actions()),
                (5, critical_actions()),
                moderate_actions(),
            ),
            rx.el.div(
                rx.icon(
                    "lightbulb",
                    class_name="mt-0.5 h-3.5 w-3.5 shrink-0 text-teal-300",
                ),
                rx.el.p(
                    GuardianState.active["lesson"],
                    class_name="text-[11px] font-medium leading-relaxed text-teal-100/75",
                ),
                class_name="mt-5 flex items-start gap-2.5 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-3.5",
            ),
            class_name=rx.cond(
                GuardianState.active["level"] >= 5,
                "max-h-[86%] w-full overflow-y-auto rounded-t-[2rem] border-t border-x border-red-400/25 bg-[#0B0A16] px-5 pb-6 pt-3",
                "max-h-[86%] w-full overflow-y-auto rounded-t-[2rem] border-t border-x border-amber-300/25 bg-[#0B1020] px-5 pb-6 pt-3",
            ),
        ),
        class_name="absolute inset-0 z-30 flex items-end bg-[#050813]/85 backdrop-blur-sm transition-opacity duration-500",
    )


def guardian_overlay() -> rx.Component:
    return rx.cond(GuardianState.overlay_open, overlay_card(), rx.fragment())
