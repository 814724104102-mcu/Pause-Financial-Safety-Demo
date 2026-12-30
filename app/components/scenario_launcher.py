from app.components.payment_check import payment_check
import reflex as rx

from app.states.guardian_state import GuardianState, Scenario


def level_tag(scenario: Scenario) -> rx.Component:
    return rx.el.span(
        rx.match(
            scenario["level"],
            (1, "L1 · Silent record"),
            (2, "L2 · Mild badge"),
            (3, "L3 · Explain + choose"),
            (4, "L4 · Cooldown + verify"),
            (5, "L5 · Hard block"),
            "L1",
        ),
        class_name=rx.match(
            scenario["level"],
            (
                5,
                "w-fit rounded-full border border-red-400/25 bg-red-400/10 px-2 py-0.5 text-[10px] font-semibold text-red-200",
            ),
            (
                4,
                "w-fit rounded-full border border-amber-300/25 bg-amber-300/10 px-2 py-0.5 text-[10px] font-semibold text-amber-200",
            ),
            (
                3,
                "w-fit rounded-full border border-amber-300/20 bg-amber-300/[0.07] px-2 py-0.5 text-[10px] font-semibold text-amber-100/90",
            ),
            "w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
        ),
    )


def scenario_card(scenario: Scenario, **props) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    scenario["name"],
                    class_name="text-sm font-semibold leading-snug text-white",
                ),
                rx.el.p(
                    scenario["hint"],
                    class_name="mt-1 text-xs font-medium text-indigo-200/55",
                ),
                class_name="min-w-0 flex-1 text-left",
            ),
            rx.el.div(
                rx.el.p(
                    f"{scenario['risk_score']}",
                    class_name=rx.cond(
                        scenario["level"] >= 5,
                        "text-lg font-semibold text-red-300",
                        rx.cond(
                            scenario["level"] >= 3,
                            "text-lg font-semibold text-amber-300",
                            "text-lg font-semibold text-teal-300",
                        ),
                    ),
                ),
                rx.el.p(
                    "risk",
                    class_name="text-[10px] font-medium uppercase tracking-wider text-indigo-200/40",
                ),
                class_name="shrink-0 text-right",
            ),
            class_name="flex items-start gap-3",
        ),
        rx.el.div(
            level_tag(scenario),
            rx.el.span(
                scenario["channel"],
                class_name="w-fit rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider text-indigo-200/60",
            ),
            rx.cond(
                GuardianState.injected_ids.contains(scenario["id"]),
                rx.el.span(
                    "injected",
                    class_name="w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
                ),
                rx.fragment(),
            ),
            rx.el.span(
                rx.icon("play", class_name="h-3 w-3 text-indigo-100/70"),
                class_name="ml-auto flex h-6 w-6 items-center justify-center rounded-full border border-white/10 bg-white/5",
            ),
            class_name="mt-3 flex flex-wrap items-center gap-2",
        ),
        on_click=GuardianState.launch(scenario["id"]),
        class_name="w-full rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4 transition-all duration-300 hover:border-white/15 hover:bg-white/[0.06] cursor-pointer",
        **props,
    )


def scenario_launcher() -> rx.Component:
    return rx.el.section(
        payment_check(),
        rx.el.div(
            rx.el.div(
                rx.icon("flask-conical", class_name="h-4 w-4 text-teal-300"),
                rx.el.span(
                    "Scenario launcher",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.button(
                "Clear injected",
                on_click=GuardianState.clear_demo,
                class_name="text-[11px] font-medium text-indigo-200/50 transition-colors hover:text-white cursor-pointer",
            ),
            class_name="flex items-center justify-between",
        ),
        rx.el.p(
            "Each card injects a scripted attempt into one channel of the phone. Risk is scored "
            "from manipulation pressure, baseline mismatch, value, reversibility and "
            "channel trust — the score alone decides how loudly Pause responds.",
            class_name="mt-3 text-sm font-medium leading-relaxed text-indigo-200/60",
        ),
        rx.el.div(
            rx.foreach(
                GuardianState.scenarios,
                lambda s: scenario_card(s, key=s["id"]),
            ),
            class_name="mt-5 grid grid-cols-1 gap-3 md:grid-cols-2",
        ),
        rx.el.div(
            rx.icon("file-clock", class_name="h-4 w-4 shrink-0 text-teal-300"),
            rx.el.p(
                f"{GuardianState.events.length()} events in this session · "
                f"{GuardianState.quiet_records} kept quiet · "
                f"{GuardianState.serious_records} needed you",
                class_name="text-xs font-medium text-teal-100/80",
            ),
            class_name="mt-5 flex items-center gap-3 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
        ),
        class_name="w-full rounded-3xl border border-white/10 bg-white/[0.03] p-6",
    )
