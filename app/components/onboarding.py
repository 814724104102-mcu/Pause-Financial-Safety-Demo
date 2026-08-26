import reflex as rx

from app.states.onboarding_state import OnboardingState

CHIP_BASE = "px-5 py-3 rounded-full text-sm font-medium border transition-all duration-200 cursor-pointer w-fit"
CHIP_ON = f"{CHIP_BASE} bg-teal-400/15 border-teal-300/60 text-teal-100"
CHIP_OFF = f"{CHIP_BASE} bg-white/5 border-white/10 text-indigo-100/70 hover:border-teal-300/40 hover:text-white"


def single_chip(label: str, selected: rx.Var[bool], on_click) -> rx.Component:
    return rx.el.button(
        rx.cond(
            selected,
            rx.icon("check", class_name="h-4 w-4 text-teal-300"),
            rx.el.span(""),
        ),
        rx.el.span(label),
        on_click=on_click,
        class_name=rx.cond(
            selected,
            f"{CHIP_ON} flex items-center gap-2",
            f"{CHIP_OFF} flex items-center gap-2",
        ),
    )


def amount_chip(value: str) -> rx.Component:
    return single_chip(
        value,
        OnboardingState.typical_amount == value,
        OnboardingState.pick_amount(value),
    )


def frequency_chip(value: str) -> rx.Component:
    return single_chip(
        value,
        OnboardingState.shopping_frequency == value,
        OnboardingState.pick_frequency(value),
    )


def channel_chip(value: str) -> rx.Component:
    return single_chip(
        value,
        OnboardingState.preferred_channels.contains(value),
        OnboardingState.toggle_channel(value),
    )


def time_chip(value: str) -> rx.Component:
    return single_chip(
        value,
        OnboardingState.active_times.contains(value),
        OnboardingState.toggle_time(value),
    )


def step_body() -> rx.Component:
    return rx.el.div(
        rx.match(
            OnboardingState.step,
            (
                0,
                rx.el.div(
                    rx.foreach(OnboardingState.amount_options, amount_chip),
                    class_name="flex flex-wrap gap-3",
                ),
            ),
            (
                1,
                rx.el.div(
                    rx.foreach(
                        OnboardingState.frequency_options, frequency_chip
                    ),
                    class_name="flex flex-wrap gap-3",
                ),
            ),
            (
                2,
                rx.el.div(
                    rx.foreach(OnboardingState.channel_options, channel_chip),
                    class_name="flex flex-wrap gap-3",
                ),
            ),
            rx.el.div(
                rx.foreach(OnboardingState.time_options, time_chip),
                class_name="flex flex-wrap gap-3",
            ),
        ),
        class_name="min-h-[112px]",
    )


def dot(index: int) -> rx.Component:
    return rx.el.div(
        class_name=rx.cond(
            OnboardingState.step >= index,
            "h-1.5 w-10 rounded-full bg-teal-300 transition-all duration-500",
            "h-1.5 w-10 rounded-full bg-white/15 transition-all duration-500",
        )
    )


def onboarding_panel() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("shield-check", class_name="h-5 w-5 text-teal-300"),
                rx.el.span(
                    "10-second setup — no quiz",
                    class_name="text-xs font-semibold tracking-widest uppercase text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.div(
                rx.foreach(rx.Var.range(4), dot),
                class_name="flex items-center gap-2",
            ),
            class_name="flex flex-wrap items-center justify-between gap-4",
        ),
        rx.el.h2(
            OnboardingState.current_title,
            class_name="mt-8 text-3xl md:text-4xl font-semibold text-white leading-tight max-w-xl",
        ),
        rx.el.p(
            OnboardingState.current_hint,
            class_name="mt-3 text-base font-medium text-indigo-200/70 max-w-lg",
        ),
        rx.el.div(step_body(), class_name="mt-8"),
        rx.el.div(
            rx.el.div(
                rx.cond(
                    OnboardingState.step > 0,
                    rx.el.button(
                        rx.icon("arrow-left", class_name="h-4 w-4"),
                        "Back",
                        on_click=OnboardingState.prev_step,
                        class_name="flex items-center gap-2 px-5 py-3 rounded-xl text-sm font-medium text-indigo-200/80 border border-white/10 hover:bg-white/5 transition-colors",
                    ),
                    rx.el.button(
                        "Skip with sensible defaults",
                        on_click=OnboardingState.skip,
                        class_name="px-5 py-3 rounded-xl text-sm font-medium text-indigo-200/70 hover:text-white transition-colors",
                    ),
                ),
                class_name="flex",
            ),
            rx.el.button(
                rx.cond(
                    OnboardingState.step < 3, "Continue", "Enter my device"
                ),
                rx.icon("arrow-right", class_name="h-4 w-4"),
                disabled=~OnboardingState.can_advance,
                on_click=OnboardingState.next_step,
                class_name=rx.cond(
                    OnboardingState.can_advance,
                    "flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-400 text-[#0B1020] text-sm font-semibold hover:bg-teal-300 transition-colors",
                    "flex items-center gap-2 px-6 py-3 rounded-xl bg-white/10 text-indigo-200/40 text-sm font-semibold cursor-not-allowed",
                ),
            ),
            class_name="mt-10 flex flex-wrap items-center justify-between gap-4",
        ),
        class_name="w-full max-w-2xl rounded-3xl border border-white/10 bg-white/[0.04] backdrop-blur p-8 md:p-10",
    )
