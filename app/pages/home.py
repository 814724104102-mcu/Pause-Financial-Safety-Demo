import reflex as rx

from app.components.baseline_panel import baseline_panel
from app.components.firewall_panel import firewall_panel
from app.components.guardian_brain import guardian_brain_panel
from app.components.judge_deck import deck_gear, judge_deck
from app.components.onboarding import onboarding_panel
from app.components.phone_frame import phone_frame
from app.components.scenario_launcher import scenario_launcher
from app.components.trusted_circle import trusted_circle_panel
from app.components.workspace_nav import workspace_nav
from app.states.onboarding_state import OnboardingState
from app.states.workspace_state import WorkspaceState


def brand_mark() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("shield-half", class_name="h-5 w-5 text-[#0B1020]"),
            class_name="flex h-10 w-10 items-center justify-center rounded-2xl bg-teal-300",
        ),
        rx.el.div(
            rx.el.p(
                "Pause",
                class_name="text-lg font-semibold tracking-tight text-white",
            ),
            rx.el.p(
                "Financial cognitive firewall",
                class_name="text-[11px] font-medium uppercase tracking-widest text-indigo-200/45",
            ),
        ),
        class_name="flex items-center gap-3",
    )


def top_bar() -> rx.Component:
    return rx.el.header(
        brand_mark(),
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    class_name="h-2 w-2 rounded-full bg-teal-300 animate-pulse"
                ),
                rx.el.span(
                    "On-device · no network",
                    class_name="text-xs font-medium text-teal-200",
                ),
                class_name="flex items-center gap-2 rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-3 py-1.5 w-fit",
            ),
            deck_gear(),
            class_name="flex items-center gap-3",
        ),
        class_name="flex w-full items-center justify-between gap-4 border-b border-white/[0.07] px-6 py-5 md:px-10",
    )


def intro_copy() -> rx.Component:
    return rx.el.div(
        rx.el.p(
            "Step 1 of the demo",
            class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/70",
        ),
        rx.el.h1(
            "Protection that learns you in ten seconds.",
            class_name="mt-4 text-4xl md:text-5xl font-semibold leading-[1.1] tracking-tight text-white max-w-xl",
        ),
        rx.el.p(
            "No course, no quiz. Four taps seed a private behavioural baseline, then you step "
            "straight into an ordinary day on your phone — messages, browsing, payments, calls and scans.",
            class_name="mt-5 max-w-xl text-base font-medium leading-relaxed text-indigo-200/65",
        ),
        class_name="w-full",
    )


def onboarding_view() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            intro_copy(),
            rx.el.div(
                onboarding_panel(), class_name="mt-10 flex w-full justify-start"
            ),
            class_name="w-full max-w-3xl",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    "Your simulated device",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-indigo-200/45",
                ),
                rx.el.p(
                    "Unlocks once the baseline is seeded",
                    class_name="mt-1 text-sm font-medium text-indigo-200/60",
                ),
                class_name="mb-5 text-center",
            ),
            rx.el.div(
                phone_frame(),
                class_name="pointer-events-none opacity-30 blur-[2px] transition-all duration-700",
            ),
            class_name="hidden xl:flex w-full flex-col items-center",
        ),
        class_name="flex w-full flex-1 min-w-0 flex-col items-start justify-center gap-12 px-6 py-12 md:px-10 xl:flex-row xl:items-center",
    )


def section_header(eyebrow: str, title: str, description: str) -> rx.Component:
    return rx.el.div(
        rx.el.p(
            eyebrow,
            class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/70",
        ),
        rx.el.h1(
            title,
            class_name="mt-3 text-3xl font-semibold leading-tight tracking-tight text-white md:text-4xl",
        ),
        rx.el.p(
            description,
            class_name="mt-3 max-w-2xl text-sm font-medium leading-relaxed text-indigo-200/65",
        ),
        class_name="w-full",
    )


def workspace_content() -> rx.Component:
    return rx.match(
        WorkspaceState.active_section,
        ("device", rx.el.div(scenario_launcher(), class_name="mt-8 w-full")),
        ("firewall", rx.el.div(firewall_panel(), class_name="mt-8 w-full")),
        ("brain", rx.el.div(guardian_brain_panel(), class_name="mt-8 w-full")),
        ("circle", rx.el.div(trusted_circle_panel(), class_name="mt-8 w-full")),
        ("baseline", rx.el.div(baseline_panel(), class_name="mt-8 w-full")),
        rx.el.div(scenario_launcher(), class_name="mt-8 w-full"),
    )


def hub_view() -> rx.Component:
    return rx.el.div(
        rx.el.aside(
            rx.el.p(
                "Workspace",
                class_name="px-3 text-[10px] font-semibold uppercase tracking-widest text-indigo-200/35",
            ),
            rx.el.div(workspace_nav(), class_name="mt-3"),
            rx.el.div(
                rx.icon(
                    "shield-check", class_name="h-4 w-4 shrink-0 text-teal-300"
                ),
                rx.el.p(
                    "Local-first protection is active.",
                    class_name="text-[11px] font-medium leading-relaxed text-teal-100/70",
                ),
                class_name="mt-auto flex items-start gap-2 rounded-xl border border-teal-300/15 bg-teal-400/[0.06] p-3",
            ),
            class_name="flex w-full shrink-0 flex-col gap-2 md:w-52",
        ),
        rx.el.div(
            rx.el.div(
                section_header(
                    rx.match(
                        WorkspaceState.active_section,
                        ("device", "Device workspace"),
                        ("firewall", "Live protection"),
                        ("brain", "Decision intelligence"),
                        ("circle", "Human backup"),
                        ("baseline", "Personal profile"),
                        "Workspace",
                    ),
                    rx.match(
                        WorkspaceState.active_section,
                        ("device", "An ordinary day, quietly watched."),
                        ("firewall", "The firewall is always listening."),
                        ("brain", "See why Pause chose to act."),
                        ("circle", "Protection is stronger together."),
                        ("baseline", "Your baseline, in plain language."),
                        "Pause workspace",
                    ),
                    rx.match(
                        WorkspaceState.active_section,
                        (
                            "device",
                            "Launch a scripted attempt from the console and watch the simulated device respond.",
                        ),
                        (
                            "firewall",
                            "Inspect live traffic, five protection layers, and graduated risk responses in real time.",
                        ),
                        (
                            "brain",
                            "Open reasoning or the protection timeline without crowding the device demo.",
                        ),
                        (
                            "circle",
                            "Manage trusted contacts and inspect simulated notifications.",
                        ),
                        (
                            "baseline",
                            "Review the seeded habits Pause treats as ordinary for you.",
                        ),
                        "Choose a workspace section.",
                    ),
                ),
                workspace_content(),
                class_name="min-w-0 flex-1",
            ),
            rx.cond(
                WorkspaceState.device_active,
                rx.el.div(
                    phone_frame(),
                    class_name="flex w-full justify-center lg:w-auto lg:shrink-0",
                ),
                rx.fragment(),
            ),
            class_name="flex min-w-0 flex-1 flex-col gap-10 lg:flex-row lg:items-start",
        ),
        class_name="flex w-full flex-1 min-w-0 flex-col gap-6 px-6 py-10 md:px-10 md:flex-row",
    )


def home_page() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            class_name="pointer-events-none absolute -left-40 -top-40 h-96 w-96 rounded-full bg-indigo-500/20 blur-3xl"
        ),
        rx.el.div(
            class_name="pointer-events-none absolute -right-32 top-1/3 h-96 w-96 rounded-full bg-teal-400/10 blur-3xl"
        ),
        rx.el.div(
            top_bar(),
            rx.cond(OnboardingState.completed, hub_view(), onboarding_view()),
            class_name="relative z-10 mx-auto flex min-h-dvh w-full max-w-[1500px] flex-col",
        ),
        judge_deck(),
        class_name="relative min-h-dvh w-full overflow-x-hidden bg-[#070B18] font-['Inter'] antialiased",
    )
