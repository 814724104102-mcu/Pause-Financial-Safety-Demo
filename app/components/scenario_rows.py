import reflex as rx

from app.states.guardian_state import GuardianState, Scenario

FLAG_BASE = "w-fit rounded-full px-2 py-0.5 text-[10px] font-semibold"


def flag_chip(scenario: Scenario) -> rx.Component:
    return rx.el.span(
        rx.match(
            scenario["level"],
            (1, "Noted quietly"),
            (2, "Pause checked this"),
            (3, "Pause wants a word"),
            (4, "Paused for verification"),
            (5, "Blocked by Pause"),
            "Noted",
        ),
        class_name=rx.match(
            scenario["level"],
            (
                5,
                f"{FLAG_BASE} border border-red-400/30 bg-red-400/10 text-red-200",
            ),
            (
                4,
                f"{FLAG_BASE} border border-amber-300/30 bg-amber-300/10 text-amber-200",
            ),
            (
                3,
                f"{FLAG_BASE} border border-amber-300/25 bg-amber-300/[0.07] text-amber-100/90",
            ),
            (
                2,
                f"{FLAG_BASE} border border-indigo-300/25 bg-indigo-300/[0.07] text-indigo-100/80",
            ),
            f"{FLAG_BASE} border border-white/10 bg-white/[0.04] text-indigo-200/60",
        ),
    )


def scam_row(scenario: Scenario, icon: str, **props) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.icon(
                    icon,
                    class_name=rx.cond(
                        scenario["level"] >= 5,
                        "h-4 w-4 text-red-300",
                        rx.cond(
                            scenario["level"] >= 3,
                            "h-4 w-4 text-amber-300",
                            "h-4 w-4 text-indigo-200/70",
                        ),
                    ),
                ),
                class_name="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-white/10 bg-white/5",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.p(
                        scenario["sender"],
                        class_name="text-sm font-semibold text-white truncate",
                    ),
                    rx.el.p(
                        scenario["time"],
                        class_name="shrink-0 text-[11px] font-medium text-indigo-200/40",
                    ),
                    class_name="flex items-center justify-between gap-3",
                ),
                rx.el.p(
                    scenario["body"],
                    class_name="mt-1 text-left text-xs font-medium leading-relaxed text-indigo-100/60 line-clamp-2",
                ),
                rx.el.div(
                    flag_chip(scenario),
                    rx.cond(
                        scenario["amount"] != "—",
                        rx.el.span(
                            scenario["amount"],
                            class_name="text-[11px] font-semibold text-white",
                        ),
                        rx.fragment(),
                    ),
                    class_name="mt-2 flex flex-wrap items-center gap-2",
                ),
                class_name="min-w-0 flex-1",
            ),
            class_name="flex items-start gap-3",
        ),
        on_click=GuardianState.open_scenario(scenario["id"]),
        class_name=rx.match(
            scenario["level"],
            (
                5,
                "w-full rounded-2xl border border-red-400/25 bg-red-400/[0.05] p-4 text-left transition-colors duration-300 hover:bg-red-400/[0.09] cursor-pointer",
            ),
            (
                4,
                "w-full rounded-2xl border border-amber-300/25 bg-amber-300/[0.05] p-4 text-left transition-colors duration-300 hover:bg-amber-300/[0.09] cursor-pointer",
            ),
            (
                3,
                "w-full rounded-2xl border border-amber-300/20 bg-amber-300/[0.04] p-4 text-left transition-colors duration-300 hover:bg-amber-300/[0.08] cursor-pointer",
            ),
            "w-full rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4 text-left transition-colors duration-300 hover:bg-white/[0.06] cursor-pointer",
        ),
        **props,
    )


def scam_section(
    items: rx.Var[list[Scenario]], icon: str, label: str
) -> rx.Component:
    return rx.cond(
        items.length() > 0,
        rx.el.div(
            rx.el.p(
                label,
                class_name="mb-2 px-1 text-[11px] font-semibold uppercase tracking-wider text-indigo-200/40",
            ),
            rx.el.div(
                rx.foreach(items, lambda s: scam_row(s, icon, key=s["id"])),
                class_name="flex flex-col gap-2",
            ),
            class_name="mb-4",
        ),
        rx.fragment(),
    )
