import reflex as rx

from app.states.onboarding_state import OnboardingState


def baseline_row(label: str, value: rx.Var[str], icon: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-4 w-4 text-teal-300"),
            class_name="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-teal-300/20 bg-teal-400/10",
        ),
        rx.el.div(
            rx.el.p(
                label,
                class_name="text-[11px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.p(
                value, class_name="mt-0.5 text-sm font-semibold text-white"
            ),
            class_name="min-w-0",
        ),
        class_name="flex items-center gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4",
    )


def signal_bar(label: str, width: str, tone: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                label, class_name="text-xs font-medium text-indigo-100/70"
            ),
            rx.el.span(width, class_name="text-xs font-semibold text-teal-200"),
            class_name="flex items-center justify-between",
        ),
        rx.el.div(
            rx.el.div(class_name=tone),
            class_name="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10",
        ),
        class_name="w-full",
    )


def baseline_panel() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.icon("activity", class_name="h-4 w-4 text-teal-300"),
                rx.el.span(
                    "Behavioural baseline",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.button(
                "Redo setup",
                on_click=OnboardingState.restart,
                class_name="text-[11px] font-medium text-indigo-200/50 hover:text-white transition-colors",
            ),
            class_name="flex items-center justify-between",
        ),
        rx.el.p(
            "Seeded from your four taps. Everything below is what Pause now treats as ordinary for you.",
            class_name="mt-3 text-sm font-medium text-indigo-200/60",
        ),
        rx.el.div(
            baseline_row(
                "Typical payment", OnboardingState.typical_amount, "wallet"
            ),
            baseline_row(
                "Online spend rhythm",
                OnboardingState.shopping_frequency,
                "repeat",
            ),
            baseline_row(
                "Trusted channels", OnboardingState.channels_label, "layers"
            ),
            baseline_row("Active hours", OnboardingState.times_label, "clock"),
            class_name="mt-5 flex flex-col gap-3",
        ),
        rx.el.div(
            rx.el.p(
                "Live signal check",
                class_name="text-[11px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                signal_bar(
                    "Manipulation pressure",
                    "None",
                    "h-full w-[6%] rounded-full bg-teal-300 transition-all duration-700",
                ),
                signal_bar(
                    "Baseline deviation",
                    "Low",
                    "h-full w-[12%] rounded-full bg-teal-300 transition-all duration-700",
                ),
                signal_bar(
                    "Channel trust",
                    "High",
                    "h-full w-[92%] rounded-full bg-teal-300 transition-all duration-700",
                ),
                class_name="mt-4 flex flex-col gap-4",
            ),
            class_name="mt-6 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5",
        ),
        rx.el.div(
            rx.icon(
                "shield-check", class_name="h-4 w-4 shrink-0 text-teal-300"
            ),
            rx.el.p(
                "Nothing needs your attention. Pause stays silent until pressure and behaviour disagree.",
                class_name="text-xs font-medium text-teal-100/80",
            ),
            class_name="mt-6 flex items-start gap-3 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
        ),
        class_name="w-full rounded-3xl border border-white/10 bg-white/[0.03] p-6 lg:max-w-sm",
    )
