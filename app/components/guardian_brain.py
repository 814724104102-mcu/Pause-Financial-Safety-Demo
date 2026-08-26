import reflex as rx

from app.states.guardian_state import GuardianEvent, GuardianState, Lesson
from app.states.insight_state import InsightState


def confidence_bar(
    label: str, value: rx.Var[int], note: rx.Var[str]
) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                label,
                class_name="text-xs font-medium text-indigo-100/75",
            ),
            rx.el.span(
                f"{value}%",
                class_name=rx.cond(
                    value >= 70,
                    "text-xs font-semibold text-amber-200",
                    "text-xs font-semibold text-teal-200",
                ),
            ),
            class_name="flex items-center justify-between gap-3",
        ),
        rx.el.div(
            rx.el.div(
                class_name=rx.cond(
                    value >= 85,
                    "h-full rounded-full bg-red-400/80 transition-all duration-700",
                    rx.cond(
                        value >= 70,
                        "h-full rounded-full bg-amber-300/80 transition-all duration-700",
                        "h-full rounded-full bg-teal-300/80 transition-all duration-700",
                    ),
                ),
                style={"width": f"{value}%"},
            ),
            class_name="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10",
        ),
        rx.el.p(
            note,
            class_name="mt-1.5 text-[11px] font-medium leading-relaxed text-indigo-200/55",
        ),
        class_name="w-full",
    )


def signal_chip(signal: rx.Var[str]) -> rx.Component:
    return rx.el.span(
        signal,
        class_name="w-fit rounded-full border border-white/10 bg-white/[0.05] px-2.5 py-1 text-[11px] font-medium text-indigo-100/80",
    )


def level_badge(level: rx.Var[int]) -> rx.Component:
    return rx.el.span(
        rx.match(
            level,
            (1, "Level 1 · Silent record"),
            (2, "Level 2 · Mild badge"),
            (3, "Level 3 · Explain and ask"),
            (4, "Level 4 · Cooldown and verify"),
            (5, "Level 5 · Hard block"),
            "No intervention",
        ),
        class_name=rx.match(
            level,
            (
                5,
                "w-fit rounded-full border border-red-400/25 bg-red-400/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-red-200",
            ),
            (
                4,
                "w-fit rounded-full border border-amber-300/25 bg-amber-300/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-amber-200",
            ),
            (
                3,
                "w-fit rounded-full border border-amber-300/20 bg-amber-300/[0.07] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-amber-100/90",
            ),
            "w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-teal-200",
        ),
    )


def risk_dial() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                "Composite risk score",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                rx.el.span(
                    f"{GuardianState.focus['risk_score']}",
                    class_name=rx.cond(
                        GuardianState.focus["level"] >= 5,
                        "text-3xl font-semibold tracking-tight text-red-300",
                        rx.cond(
                            GuardianState.focus["level"] >= 3,
                            "text-3xl font-semibold tracking-tight text-amber-300",
                            "text-3xl font-semibold tracking-tight text-teal-300",
                        ),
                    ),
                ),
                rx.el.span(
                    "/ 100",
                    class_name="text-xs font-medium text-indigo-200/45",
                ),
                class_name="mt-1 flex items-baseline gap-1.5",
            ),
            class_name="min-w-0",
        ),
        rx.el.div(
            level_badge(GuardianState.focus["level"]),
            rx.el.p(
                f"Outcome: {GuardianState.focus_outcome}",
                class_name="mt-2 text-[11px] font-medium text-indigo-200/55",
            ),
            class_name="text-right shrink-0",
        ),
        class_name="flex items-start justify-between gap-4 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
    )


def comparison_row(label: str, icon: str, note: rx.Var[str]) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-4 w-4 text-teal-300"),
            class_name="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-teal-300/20 bg-teal-400/10",
        ),
        rx.el.div(
            rx.el.p(
                label,
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.p(
                note,
                class_name="mt-1 text-xs font-medium leading-relaxed text-indigo-100/75",
            ),
            class_name="min-w-0",
        ),
        class_name="flex items-start gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4",
    )


def brain_body() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    "Reasoning for",
                    class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
                ),
                rx.el.p(
                    GuardianState.focus["name"],
                    class_name="mt-1 text-sm font-semibold leading-snug text-white",
                ),
                rx.el.p(
                    GuardianState.focus["headline"],
                    class_name="mt-1 text-xs font-medium text-indigo-200/60",
                ),
                class_name="min-w-0 flex-1",
            ),
            rx.el.span(
                GuardianState.focus["channel"],
                class_name="w-fit shrink-0 rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider text-indigo-200/60",
            ),
            class_name="flex items-start gap-3",
        ),
        risk_dial(),
        rx.el.div(
            rx.el.p(
                "Detected techniques",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                rx.foreach(GuardianState.focus["signals"], signal_chip),
                class_name="mt-2.5 flex flex-wrap gap-2",
            ),
            class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
        ),
        rx.el.div(
            rx.el.p(
                "Signal confidence",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                confidence_bar(
                    "Manipulation pressure",
                    GuardianState.focus["manipulation"],
                    GuardianState.focus["reason"],
                ),
                confidence_bar(
                    "Baseline mismatch",
                    GuardianState.focus["baseline_mismatch"],
                    GuardianState.focus["baseline_note"],
                ),
                confidence_bar(
                    "Transaction value weight",
                    GuardianState.focus["value"],
                    GuardianState.focus["value_note"],
                ),
                confidence_bar(
                    "Irreversibility",
                    GuardianState.focus["irreversibility"],
                    GuardianState.focus["reversibility_note"],
                ),
                confidence_bar(
                    "Channel trust gap",
                    GuardianState.focus_trust_gap,
                    GuardianState.focus["trust_note"],
                ),
                class_name="mt-4 flex flex-col gap-5",
            ),
            class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
        ),
        rx.el.div(
            comparison_row(
                "Baseline comparison",
                "activity",
                GuardianState.focus["baseline_note"],
            ),
            comparison_row(
                "Amount asked",
                "wallet",
                f"{GuardianState.focus['amount']} · {GuardianState.focus['value_note']}",
            ),
            comparison_row(
                "Reversibility",
                "undo-2",
                GuardianState.focus["reversibility_note"],
            ),
            comparison_row(
                "Channel trust",
                "radio-tower",
                GuardianState.focus["trust_note"],
            ),
            class_name="grid grid-cols-1 gap-3 md:grid-cols-2",
        ),
        rx.el.div(
            rx.icon(
                "lightbulb",
                class_name="mt-0.5 h-4 w-4 shrink-0 text-teal-300",
            ),
            rx.el.p(
                GuardianState.focus["lesson"],
                class_name="text-xs font-medium leading-relaxed text-teal-100/80",
            ),
            class_name="flex items-start gap-3 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
        ),
        class_name="flex flex-col gap-4",
    )


def brain_empty() -> rx.Component:
    return rx.el.div(
        rx.icon("brain", class_name="h-6 w-6 text-teal-300"),
        rx.el.p(
            "Nothing to reason about yet.",
            class_name="mt-3 text-sm font-semibold text-white",
        ),
        rx.el.p(
            "Launch a scripted attempt and the Guardian Brain will show every signal it "
            "weighed, how it compared against your baseline, and why it chose that level "
            "of response.",
            class_name="mt-2 max-w-md text-xs font-medium leading-relaxed text-indigo-200/60",
        ),
        class_name="flex flex-col items-center justify-center rounded-2xl border border-white/[0.07] bg-white/[0.02] px-6 py-12 text-center",
    )


def timeline_event(event: GuardianEvent, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                class_name=rx.cond(
                    event["level"] >= 5,
                    "mt-1.5 h-2 w-2 shrink-0 rounded-full bg-red-400",
                    rx.cond(
                        event["level"] >= 3,
                        "mt-1.5 h-2 w-2 shrink-0 rounded-full bg-amber-300",
                        "mt-1.5 h-2 w-2 shrink-0 rounded-full bg-teal-300",
                    ),
                )
            ),
            rx.el.div(
                class_name="mt-1 w-px flex-1 bg-white/10",
            ),
            class_name="flex w-2 flex-col items-center self-stretch",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    event["scenario"],
                    class_name="text-sm font-semibold leading-snug text-white",
                ),
                rx.el.span(
                    event["time"],
                    class_name="shrink-0 text-[11px] font-medium text-indigo-200/40",
                ),
                class_name="flex items-start justify-between gap-3",
            ),
            rx.el.p(
                event["headline"],
                class_name="mt-1 text-xs font-medium leading-relaxed text-indigo-200/60",
            ),
            rx.el.div(
                level_badge(event["level"]),
                rx.el.span(
                    f"risk {event['score']}",
                    class_name="w-fit rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10px] font-semibold text-indigo-100/70",
                ),
                rx.el.span(
                    event["channel"],
                    class_name="w-fit rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider text-indigo-200/55",
                ),
                rx.el.span(
                    event["outcome"],
                    class_name="w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
                ),
                class_name="mt-2.5 flex flex-wrap items-center gap-2",
            ),
            class_name="min-w-0 flex-1 pb-5",
        ),
        class_name="flex gap-3.5",
        **props,
    )


def lesson_card(item: Lesson, **props) -> rx.Component:
    return rx.el.div(
        rx.icon(
            "graduation-cap", class_name="mt-0.5 h-4 w-4 shrink-0 text-teal-300"
        ),
        rx.el.div(
            rx.el.p(
                item["lesson"],
                class_name="text-xs font-semibold leading-relaxed text-teal-50/90",
            ),
            rx.el.p(
                f"{item['scenario']} · {item['outcome']}",
                class_name="mt-1 text-[11px] font-medium text-teal-100/55",
            ),
            class_name="min-w-0",
        ),
        class_name="flex items-start gap-3 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
        **props,
    )


def timeline_body() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    f"{GuardianState.events.length()}",
                    class_name="text-2xl font-semibold tracking-tight text-white",
                ),
                rx.el.p(
                    "events on device",
                    class_name="mt-0.5 text-[11px] font-medium uppercase tracking-wider text-indigo-200/45",
                ),
                class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
            ),
            rx.el.div(
                rx.el.p(
                    f"{GuardianState.quiet_records}",
                    class_name="text-2xl font-semibold tracking-tight text-teal-300",
                ),
                rx.el.p(
                    "kept quiet",
                    class_name="mt-0.5 text-[11px] font-medium uppercase tracking-wider text-indigo-200/45",
                ),
                class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
            ),
            rx.el.div(
                rx.el.p(
                    f"{GuardianState.serious_records}",
                    class_name="text-2xl font-semibold tracking-tight text-amber-300",
                ),
                rx.el.p(
                    "needed you",
                    class_name="mt-0.5 text-[11px] font-medium uppercase tracking-wider text-indigo-200/45",
                ),
                class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
            ),
            class_name="grid grid-cols-1 gap-3 sm:grid-cols-3",
        ),
        rx.el.div(
            rx.el.p(
                "Protection timeline",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                rx.foreach(
                    GuardianState.timeline,
                    lambda e: timeline_event(e, key=e["id"]),
                ),
                class_name="mt-4 flex flex-col",
            ),
            class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
        ),
        rx.el.div(
            rx.el.p(
                "Lessons learned",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                rx.foreach(
                    GuardianState.lessons,
                    lambda item: lesson_card(item, key=item["lesson"]),
                ),
                class_name="mt-3 flex flex-col gap-3",
            ),
            class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
        ),
        class_name="flex flex-col gap-4",
    )


def timeline_empty() -> rx.Component:
    return rx.el.div(
        rx.icon("file-clock", class_name="h-6 w-6 text-teal-300"),
        rx.el.p(
            "No protection events yet.",
            class_name="mt-3 text-sm font-semibold text-white",
        ),
        rx.el.p(
            "Everything is quiet. As scenarios play out, each decision and the lesson it "
            "taught will be listed here — stored only on this device.",
            class_name="mt-2 max-w-md text-xs font-medium leading-relaxed text-indigo-200/60",
        ),
        class_name="flex flex-col items-center justify-center rounded-2xl border border-white/[0.07] bg-white/[0.02] px-6 py-12 text-center",
    )


def view_tab(
    label: str, icon: str, view: str, is_active: rx.Var[bool]
) -> rx.Component:
    return rx.el.button(
        rx.icon(
            icon,
            class_name=rx.cond(
                is_active,
                "h-3.5 w-3.5 text-[#0B1020]",
                "h-3.5 w-3.5 text-indigo-200/60",
            ),
        ),
        rx.el.span(label),
        on_click=InsightState.show_view(view),
        class_name=rx.cond(
            is_active,
            "flex items-center gap-2 rounded-xl bg-teal-300 px-3 py-2 text-xs font-semibold text-[#0B1020] transition-colors duration-200 cursor-pointer",
            "flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-xs font-medium text-indigo-200/65 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
        ),
    )


def panel_header() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("brain", class_name="h-4 w-4 text-teal-300"),
                rx.el.span(
                    "Guardian brain",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.button(
                rx.el.span(
                    rx.cond(
                        InsightState.panel_open,
                        "Hide reasoning",
                        "Show reasoning",
                    )
                ),
                rx.icon(
                    rx.cond(
                        InsightState.panel_open,
                        "chevron-up",
                        "chevron-down",
                    ),
                    class_name="h-3.5 w-3.5 text-indigo-200/60",
                ),
                on_click=InsightState.toggle_panel,
                class_name="flex items-center gap-1.5 rounded-xl border border-white/10 px-3 py-1.5 text-[11px] font-medium text-indigo-200/65 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
            ),
            class_name="flex items-center justify-between gap-4",
        ),
        rx.el.p(
            "Open the reasoning to inspect exactly which signals fired, how they compared "
            "with your baseline, and every protection event recorded so far.",
            class_name="mt-3 text-sm font-medium leading-relaxed text-indigo-200/60",
        ),
        class_name="w-full",
    )


def guardian_brain_panel() -> rx.Component:
    return rx.el.section(
        panel_header(),
        rx.cond(
            InsightState.panel_open,
            rx.el.div(
                rx.el.div(
                    view_tab(
                        "Reasoning",
                        "brain",
                        "brain",
                        InsightState.brain_active,
                    ),
                    view_tab(
                        "Protection timeline",
                        "file-clock",
                        "timeline",
                        InsightState.timeline_active,
                    ),
                    class_name="flex flex-wrap items-center gap-2",
                ),
                rx.cond(
                    InsightState.brain_active,
                    rx.cond(
                        GuardianState.has_focus,
                        brain_body(),
                        brain_empty(),
                    ),
                    rx.cond(
                        GuardianState.events.length() > 0,
                        timeline_body(),
                        timeline_empty(),
                    ),
                ),
                class_name="mt-5 flex flex-col gap-5 transition-all duration-500",
            ),
            rx.fragment(),
        ),
        class_name="w-full rounded-3xl border border-white/10 bg-white/[0.03] p-6",
    )
