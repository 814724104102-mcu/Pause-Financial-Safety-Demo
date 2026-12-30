import reflex as rx

from app.states.firewall_state import FirewallLayer, FirewallState, Packet


def status_dot() -> rx.Component:
    return rx.el.span(
        class_name=rx.match(
            FirewallState.tone,
            ("red", "h-2 w-2 rounded-full bg-red-400 animate-pulse"),
            ("amber", "h-2 w-2 rounded-full bg-amber-300 animate-pulse"),
            "h-2 w-2 rounded-full bg-teal-300 animate-pulse",
        )
    )


def status_pill() -> rx.Component:
    return rx.el.span(
        rx.match(
            FirewallState.mode,
            ("scanning", "Scanning"),
            ("blocked", "Blocked"),
            ("held", "Held for verification"),
            ("flagged", "Flagged quietly"),
            "Protected",
        ),
        class_name=rx.match(
            FirewallState.mode,
            (
                "blocked",
                "w-fit rounded-full border border-red-400/25 bg-red-400/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-red-200",
            ),
            (
                "held",
                "w-fit rounded-full border border-amber-300/25 bg-amber-300/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-amber-200",
            ),
            (
                "flagged",
                "w-fit rounded-full border border-amber-300/20 bg-amber-300/[0.07] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-amber-100/90",
            ),
            (
                "scanning",
                "w-fit rounded-full border border-teal-300/25 bg-teal-400/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-teal-100",
            ),
            "w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-teal-200",
        ),
    )


def counter_tile(label: str, value: rx.Var[int], tone: str) -> rx.Component:
    return rx.el.div(
        rx.el.p(
            value.to_string(),
            class_name={
                "teal": "text-2xl font-semibold tracking-tight text-teal-300",
                "amber": "text-2xl font-semibold tracking-tight text-amber-300",
                "red": "text-2xl font-semibold tracking-tight text-red-300",
                "white": "text-2xl font-semibold tracking-tight text-white",
            }[tone],
        ),
        rx.el.p(
            label,
            class_name="mt-0.5 text-[10px] font-medium uppercase tracking-wider text-indigo-200/45",
        ),
        class_name="w-full rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
    )


def scan_meter() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                "Inspection sweep",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.span(
                f"{FirewallState.scan_pct}%",
                class_name="text-[11px] font-semibold text-teal-200",
            ),
            class_name="flex items-center justify-between gap-3",
        ),
        rx.el.div(
            rx.el.div(
                class_name=rx.match(
                    FirewallState.tone,
                    (
                        "red",
                        "h-full rounded-full bg-red-400/80 transition-all duration-500",
                    ),
                    (
                        "amber",
                        "h-full rounded-full bg-amber-300/80 transition-all duration-500",
                    ),
                    "h-full rounded-full bg-teal-300/80 transition-all duration-500",
                ),
                style={"width": f"{FirewallState.scan_pct}%"},
            ),
            class_name="relative mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10",
        ),
        class_name="mt-4 w-full",
    )


def layer_row(layer: FirewallLayer, **props) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(
                rx.match(
                    layer["status"],
                    ("alert", "shield-alert"),
                    ("watch", "shield-question"),
                    ("checking", "loader"),
                    "shield-check",
                ),
                class_name=rx.match(
                    layer["status"],
                    ("alert", "h-4 w-4 text-red-300"),
                    ("watch", "h-4 w-4 text-amber-300"),
                    ("checking", "h-4 w-4 text-teal-200 animate-spin"),
                    "h-4 w-4 text-teal-300",
                ),
            ),
            class_name=rx.match(
                layer["status"],
                (
                    "alert",
                    "flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-red-400/25 bg-red-400/10",
                ),
                (
                    "watch",
                    "flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-300/25 bg-amber-300/10",
                ),
                "flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-teal-300/20 bg-teal-400/10",
            ),
        ),
        rx.el.div(
            rx.el.p(
                layer["name"],
                class_name="text-xs font-semibold text-white",
            ),
            rx.el.p(
                layer["note"],
                class_name="mt-1 text-[11px] font-medium leading-relaxed text-indigo-200/55",
            ),
            class_name="min-w-0 flex-1",
        ),
        rx.el.span(
            rx.match(
                layer["status"],
                ("alert", "signal found"),
                ("watch", "worth noting"),
                ("checking", "checking"),
                "clear",
            ),
            class_name=rx.match(
                layer["status"],
                (
                    "alert",
                    "w-fit shrink-0 rounded-full border border-red-400/25 bg-red-400/10 px-2 py-0.5 text-[10px] font-semibold text-red-200",
                ),
                (
                    "watch",
                    "w-fit shrink-0 rounded-full border border-amber-300/25 bg-amber-300/10 px-2 py-0.5 text-[10px] font-semibold text-amber-200",
                ),
                (
                    "checking",
                    "w-fit shrink-0 rounded-full border border-white/10 bg-white/[0.05] px-2 py-0.5 text-[10px] font-semibold text-indigo-100/70",
                ),
                "w-fit shrink-0 rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
            ),
        ),
        class_name="flex items-start gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-4",
        **props,
    )


def packet_row(packet: Packet, **props) -> rx.Component:
    return rx.el.div(
        rx.el.span(
            packet["time"],
            class_name="w-[62px] shrink-0 font-mono text-[10px] font-medium text-indigo-200/40",
        ),
        rx.el.span(
            packet["channel"],
            class_name="hidden w-[64px] shrink-0 text-[10px] font-medium uppercase tracking-wider text-indigo-200/45 sm:block",
        ),
        rx.el.div(
            rx.el.p(
                packet["label"],
                class_name="truncate text-xs font-semibold text-white",
            ),
            rx.el.p(
                packet["detail"],
                class_name="mt-0.5 truncate text-[11px] font-medium text-indigo-200/55",
            ),
            class_name="min-w-0 flex-1",
        ),
        rx.el.span(
            rx.match(
                packet["verdict"],
                ("inspecting", "inspecting"),
                ("blocked", "blocked"),
                ("held", "held"),
                ("flagged", "flagged"),
                ("stopped", "stopped by you"),
                ("continued", "allowed by you"),
                ("overridden", "overridden"),
                "allowed",
            ),
            class_name=rx.match(
                packet["verdict"],
                (
                    "blocked",
                    "w-fit shrink-0 rounded-full border border-red-400/25 bg-red-400/10 px-2 py-0.5 text-[10px] font-semibold text-red-200",
                ),
                (
                    "overridden",
                    "w-fit shrink-0 rounded-full border border-red-400/20 bg-red-400/[0.07] px-2 py-0.5 text-[10px] font-semibold text-red-200/90",
                ),
                (
                    "held",
                    "w-fit shrink-0 rounded-full border border-amber-300/25 bg-amber-300/10 px-2 py-0.5 text-[10px] font-semibold text-amber-200",
                ),
                (
                    "flagged",
                    "w-fit shrink-0 rounded-full border border-amber-300/20 bg-amber-300/[0.07] px-2 py-0.5 text-[10px] font-semibold text-amber-100/90",
                ),
                (
                    "inspecting",
                    "w-fit shrink-0 rounded-full border border-white/10 bg-white/[0.05] px-2 py-0.5 text-[10px] font-semibold text-indigo-100/75",
                ),
                (
                    "continued",
                    "w-fit shrink-0 rounded-full border border-amber-300/20 bg-amber-300/[0.07] px-2 py-0.5 text-[10px] font-semibold text-amber-100/90",
                ),
                "w-fit shrink-0 rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
            ),
        ),
        class_name="flex items-center gap-3 border-b border-white/[0.05] px-1 py-2.5 last:border-b-0",
        **props,
    )


def traffic_empty() -> rx.Component:
    return rx.el.div(
        rx.el.p(
            "Listening. Traffic will appear here as your simulated day unfolds.",
            class_name="text-[11px] font-medium text-indigo-200/50",
        ),
        class_name="px-1 py-6 text-center",
    )


def firewall_header() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("shield-half", class_name="h-4 w-4 text-teal-300"),
                rx.el.span(
                    "Cognitive firewall",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.div(
                status_dot(),
                status_pill(),
                class_name="flex items-center gap-2",
            ),
            class_name="flex flex-wrap items-center justify-between gap-3",
        ),
        rx.el.p(
            FirewallState.status_note,
            class_name="mt-3 max-w-2xl text-sm font-medium leading-relaxed text-indigo-200/60",
        ),
        class_name="w-full",
    )


def firewall_panel() -> rx.Component:
    return rx.el.section(
        firewall_header(),
        scan_meter(),
        rx.el.div(
            counter_tile("Inspected", FirewallState.inspected, "white"),
            counter_tile("Allowed", FirewallState.allowed, "teal"),
            counter_tile("Held", FirewallState.held, "amber"),
            counter_tile("Blocked", FirewallState.blocked, "red"),
            class_name="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4",
        ),
        rx.el.div(
            rx.el.p(
                "Protection layers",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.el.div(
                rx.foreach(
                    FirewallState.layers,
                    lambda layer: layer_row(layer, key=layer["id"]),
                ),
                class_name="mt-3 grid grid-cols-1 gap-3 lg:grid-cols-2",
            ),
            class_name="mt-5 w-full",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    "Live signal stream",
                    class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
                ),
                rx.el.span(
                    f"{FirewallState.layers_cleared}/5 layers clear",
                    class_name="text-[11px] font-medium text-indigo-200/50",
                ),
                class_name="flex items-center justify-between gap-3",
            ),
            rx.el.div(
                rx.cond(
                    FirewallState.has_traffic,
                    rx.el.div(
                        rx.foreach(
                            FirewallState.packets,
                            lambda p: packet_row(p, key=p["id"]),
                        ),
                        class_name="flex flex-col",
                    ),
                    traffic_empty(),
                ),
                class_name="mt-3 rounded-2xl border border-white/[0.07] bg-white/[0.02] px-3 py-1",
            ),
            class_name="mt-5 w-full",
        ),
        rx.el.div(
            rx.icon("cpu", class_name="h-4 w-4 shrink-0 text-teal-300"),
            rx.el.p(
                "This traffic is simulated by the demo server. "
                "Use fictional details only.",
                class_name="text-xs font-medium leading-relaxed text-teal-100/80",
            ),
            class_name="mt-5 flex items-start gap-3 rounded-2xl border border-teal-300/15 bg-teal-400/[0.06] p-4",
        ),
        on_mount=FirewallState.start_heartbeat,
        on_unmount=FirewallState.stop_heartbeat,
        class_name="w-full rounded-3xl border border-white/10 bg-white/[0.03] p-6",
    )
