import reflex as rx

from app.states.guardian_state import GuardianState, Scenario
from app.states.insight_state import InsightState
from app.states.judge_state import JudgeState
from app.states.trusted_circle_state import TrustedCircleState


def deck_gear() -> rx.Component:
    return rx.el.button(
        rx.icon(
            "settings",
            class_name=rx.cond(
                JudgeState.deck_open,
                "h-4 w-4 text-teal-200",
                "h-4 w-4 text-indigo-200/40",
            ),
        ),
        on_click=JudgeState.toggle_deck,
        title="Judge control deck",
        class_name=rx.cond(
            JudgeState.deck_open,
            "flex h-9 w-9 items-center justify-center rounded-full border border-teal-300/25 bg-teal-400/[0.08] transition-colors duration-300 cursor-pointer",
            "flex h-9 w-9 items-center justify-center rounded-full border border-white/[0.07] transition-colors duration-300 hover:border-white/15 hover:bg-white/5 cursor-pointer",
        ),
    )


def deck_scenario(scenario: Scenario, **props) -> rx.Component:
    return rx.el.button(
        rx.el.span(
            f"{scenario['risk_score']}",
            class_name=rx.cond(
                scenario["level"] >= 5,
                "text-xs font-semibold text-red-300",
                rx.cond(
                    scenario["level"] >= 3,
                    "text-xs font-semibold text-amber-300",
                    "text-xs font-semibold text-teal-300",
                ),
            ),
        ),
        rx.el.div(
            rx.el.p(
                scenario["name"],
                class_name="text-xs font-semibold leading-snug text-white text-left",
            ),
            rx.el.p(
                f"L{scenario['level']} · {scenario['channel']}",
                class_name="mt-0.5 text-[10px] font-medium uppercase tracking-wider text-indigo-200/45 text-left",
            ),
            class_name="min-w-0 flex-1",
        ),
        rx.icon("play", class_name="h-3 w-3 shrink-0 text-indigo-100/60"),
        on_click=GuardianState.launch(scenario["id"]),
        class_name="flex w-full items-center gap-3 rounded-xl border border-white/[0.07] bg-white/[0.03] px-3 py-2.5 transition-colors duration-200 hover:border-white/15 hover:bg-white/[0.06] cursor-pointer",
        **props,
    )


def deck_section(title: str, *children) -> rx.Component:
    return rx.el.div(
        rx.el.p(
            title,
            class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
        ),
        rx.el.div(*children, class_name="mt-3 flex flex-col gap-2"),
        class_name="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
    )


def ghost_button(
    label: str, icon: str, handler: rx.event.EventType
) -> rx.Component:
    return rx.el.button(
        rx.icon(icon, class_name="h-3.5 w-3.5 text-indigo-200/60"),
        rx.el.span(label),
        on_click=handler,
        class_name="flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-xs font-medium text-indigo-200/70 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
    )


def reasoning_controls() -> rx.Component:
    return rx.el.div(
        ghost_button("Show reasoning", "eye", JudgeState.set_reasoning(True)),
        ghost_button(
            "Hide reasoning", "eye-off", JudgeState.set_reasoning(False)
        ),
        rx.el.div(
            rx.el.span(
                rx.cond(
                    InsightState.panel_open,
                    "Reasoning panel visible",
                    "Reasoning panel hidden",
                ),
                class_name="text-[11px] font-medium text-indigo-200/50",
            ),
            class_name="flex items-center",
        ),
        class_name="flex flex-wrap items-center gap-2",
    )


def deck_status() -> rx.Component:
    return rx.el.div(
        rx.el.p(
            f"{GuardianState.events.length()} events · {GuardianState.injected_ids.length()} injected · "
            f"{TrustedCircleState.notifications.length()} circle alerts",
            class_name="text-[11px] font-medium text-teal-100/75",
        ),
        rx.el.p(
            f"First contact: {TrustedCircleState.primary_name}",
            class_name="mt-1 text-[11px] font-medium text-indigo-200/50",
        ),
        class_name="rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
    )


def deck_panel() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.icon(
                        "sliders_horizontal", class_name="h-4 w-4 text-teal-300"
                    ),
                    rx.el.span(
                        "Judge control deck",
                        class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                    ),
                    class_name="flex items-center gap-2",
                ),
                rx.el.button(
                    rx.icon("x", class_name="h-4 w-4 text-indigo-200/50"),
                    on_click=JudgeState.close_deck,
                    class_name="rounded-full p-1.5 transition-colors duration-200 hover:bg-white/5 cursor-pointer",
                ),
                class_name="flex items-start justify-between gap-4",
            ),
            rx.el.p(
                "Hidden operator controls for the demo. Everything here stays on this "
                "device and nothing is persisted.",
                class_name="mt-2 text-xs font-medium leading-relaxed text-indigo-200/55",
            ),
            deck_status(),
            deck_section(
                "One-click scenarios",
                rx.foreach(
                    GuardianState.scenarios,
                    lambda s: deck_scenario(s, key=s["id"]),
                ),
            ),
            deck_section("Reasoning panel", reasoning_controls()),
            deck_section(
                "Demo controls",
                rx.el.div(
                    ghost_button(
                        "Skip onboarding",
                        "fast-forward",
                        JudgeState.skip_to_hub,
                    ),
                    ghost_button(
                        "Clear injected", "eraser", GuardianState.clear_demo
                    ),
                    ghost_button(
                        "Reset trusted circle",
                        "users-round",
                        TrustedCircleState.reset_circle,
                    ),
                    class_name="flex flex-wrap items-center gap-2",
                ),
                rx.el.button(
                    rx.icon("rotate-ccw", class_name="h-4 w-4 text-[#0B1020]"),
                    rx.el.span("Full demo reset"),
                    on_click=JudgeState.full_reset,
                    class_name="mt-1 flex w-full items-center justify-center gap-2 rounded-xl bg-teal-300 px-4 py-2.5 text-xs font-semibold text-[#0B1020] transition-colors duration-200 hover:bg-teal-200 cursor-pointer",
                ),
            ),
            class_name="flex w-full max-w-[380px] flex-col gap-4 overflow-y-auto rounded-3xl border border-white/10 bg-[#0A0F1F] p-5",
        ),
        class_name="fixed right-4 top-20 bottom-4 z-40 flex justify-end transition-opacity duration-300",
    )


def judge_deck() -> rx.Component:
    return rx.cond(JudgeState.deck_open, deck_panel(), rx.fragment())
