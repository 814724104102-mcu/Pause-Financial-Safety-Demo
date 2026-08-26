import reflex as rx

from app.states.workspace_state import WorkspaceState


def nav_item(
    label: str, icon: str, section: str, active: rx.Var[bool]
) -> rx.Component:
    return rx.el.button(
        rx.icon(
            icon,
            class_name=rx.cond(
                active, "h-4 w-4 text-teal-300", "h-4 w-4 text-indigo-200/45"
            ),
        ),
        rx.el.span(label, class_name="truncate"),
        on_click=WorkspaceState.set_section(section),
        class_name=rx.cond(
            active,
            "flex min-w-0 flex-1 items-center justify-center gap-2 rounded-xl border border-teal-300/25 bg-teal-400/10 px-3 py-2.5 text-xs font-semibold text-teal-100 transition-colors duration-200 cursor-pointer md:justify-start",
            "flex min-w-0 flex-1 items-center justify-center gap-2 rounded-xl border border-transparent px-3 py-2.5 text-xs font-medium text-indigo-200/55 transition-colors duration-200 hover:border-white/10 hover:bg-white/5 hover:text-white cursor-pointer md:justify-start",
        ),
    )


def workspace_nav() -> rx.Component:
    return rx.el.nav(
        nav_item(
            "Device Demo", "smartphone", "device", WorkspaceState.device_active
        ),
        nav_item(
            "Firewall",
            "shield-check",
            "firewall",
            WorkspaceState.firewall_active,
        ),
        nav_item(
            "Guardian Brain", "brain", "brain", WorkspaceState.brain_active
        ),
        nav_item(
            "Trusted Circle",
            "users-round",
            "circle",
            WorkspaceState.circle_active,
        ),
        nav_item(
            "Baseline", "activity", "baseline", WorkspaceState.baseline_active
        ),
        class_name="flex w-full flex-wrap gap-1.5 rounded-2xl border border-white/[0.07] bg-[#0A0F1F]/80 p-1.5 backdrop-blur md:flex-nowrap md:flex-col md:border-0 md:bg-transparent md:p-0",
    )
