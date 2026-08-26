import reflex as rx

from app.states.trusted_circle_state import (
    CircleNotification,
    Contact,
    TrustedCircleState,
)


def avatar(contact: Contact) -> rx.Component:
    return rx.el.div(
        rx.el.span(
            contact["initials"],
            class_name="text-[11px] font-semibold text-[#0B1020]",
        ),
        class_name="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-teal-300",
    )


def contact_row(contact: Contact, **props) -> rx.Component:
    return rx.el.div(
        avatar(contact),
        rx.el.div(
            rx.el.p(
                contact["name"],
                class_name="text-sm font-semibold leading-snug text-white",
            ),
            rx.el.p(
                f"{contact['relation']} · notified by {contact['channel']}",
                class_name="mt-0.5 text-[11px] font-medium text-indigo-200/55",
            ),
            class_name="min-w-0 flex-1",
        ),
        rx.cond(
            TrustedCircleState.primary_id == contact["id"],
            rx.el.span(
                "First to hear",
                class_name="w-fit shrink-0 rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
            ),
            rx.el.button(
                "Make first",
                on_click=TrustedCircleState.set_primary(contact["id"]),
                class_name="shrink-0 rounded-full border border-white/10 px-2.5 py-1 text-[10px] font-medium text-indigo-200/60 transition-colors duration-200 hover:bg-white/5 hover:text-white cursor-pointer",
            ),
        ),
        rx.el.button(
            rx.icon("x", class_name="h-3.5 w-3.5 text-indigo-200/45"),
            on_click=TrustedCircleState.remove_contact(contact["id"]),
            class_name="shrink-0 rounded-full p-1.5 transition-colors duration-200 hover:bg-white/5 cursor-pointer",
        ),
        class_name="flex items-center gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-3.5",
        **props,
    )


def option(value: rx.Var[str]) -> rx.Component:
    return rx.el.option(value, value=value)


def add_contact_form() -> rx.Component:
    return rx.el.form(
        rx.el.div(
            rx.el.input(
                placeholder="Name (e.g. Ravi, my son)",
                name="name",
                class_name="w-full rounded-xl border border-white/10 bg-[#080D1C] px-3 py-2.5 text-xs font-medium text-white placeholder:text-indigo-200/30 focus:border-teal-300/50 focus:outline-hidden",
            ),
            class_name="w-full",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.select(
                    rx.foreach(TrustedCircleState.relation_options, option),
                    name="relation",
                    default_value="Daughter",
                    class_name="w-full appearance-none rounded-xl border border-white/10 bg-[#080D1C] px-3 py-2.5 text-xs font-medium text-white focus:border-teal-300/50 focus:outline-hidden",
                ),
                rx.icon(
                    "chevron-down",
                    class_name="pointer-events-none absolute right-3 top-3 h-3.5 w-3.5 text-indigo-200/45",
                ),
                class_name="relative w-full",
            ),
            rx.el.div(
                rx.el.select(
                    rx.foreach(TrustedCircleState.channel_options, option),
                    name="channel",
                    default_value="SMS",
                    class_name="w-full appearance-none rounded-xl border border-white/10 bg-[#080D1C] px-3 py-2.5 text-xs font-medium text-white focus:border-teal-300/50 focus:outline-hidden",
                ),
                rx.icon(
                    "chevron-down",
                    class_name="pointer-events-none absolute right-3 top-3 h-3.5 w-3.5 text-indigo-200/45",
                ),
                class_name="relative w-full",
            ),
            class_name="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2",
        ),
        rx.el.button(
            rx.icon("user-plus", class_name="h-4 w-4 text-[#0B1020]"),
            rx.el.span("Add to Trusted Circle"),
            type="submit",
            class_name="mt-3 flex w-full items-center justify-center gap-2 rounded-xl bg-teal-300 px-4 py-2.5 text-xs font-semibold text-[#0B1020] transition-colors duration-200 hover:bg-teal-200 cursor-pointer",
        ),
        on_submit=TrustedCircleState.add_contact,
        reset_on_submit=True,
        class_name="mt-4 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
    )


def notification_row(item: CircleNotification, **props) -> rx.Component:
    return rx.el.div(
        rx.icon(
            "bell-ring", class_name="mt-0.5 h-4 w-4 shrink-0 text-teal-300"
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    f"To {item['contact']} · {item['channel']}",
                    class_name="text-xs font-semibold text-white",
                ),
                rx.el.span(
                    item["time"],
                    class_name="shrink-0 text-[10px] font-medium text-indigo-200/40",
                ),
                class_name="flex items-start justify-between gap-3",
            ),
            rx.el.p(
                f"“{item['headline']}” — {item['scenario']} · {item['amount']}",
                class_name="mt-1 text-[11px] font-medium leading-relaxed text-indigo-200/60",
            ),
            rx.el.span(
                item["status"],
                class_name="mt-2 w-fit rounded-full border border-teal-300/20 bg-teal-400/[0.08] px-2 py-0.5 text-[10px] font-semibold text-teal-200",
            ),
            class_name="min-w-0 flex-1",
        ),
        class_name="flex items-start gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.03] p-3.5",
        **props,
    )


def notifications_block() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                "Mocked notifications",
                class_name="text-[10px] font-semibold uppercase tracking-wider text-indigo-200/45",
            ),
            rx.cond(
                TrustedCircleState.notifications.length() > 0,
                rx.el.button(
                    "Clear",
                    on_click=TrustedCircleState.clear_notifications,
                    class_name="text-[11px] font-medium text-indigo-200/50 transition-colors hover:text-white cursor-pointer",
                ),
                rx.fragment(),
            ),
            class_name="flex items-center justify-between gap-3",
        ),
        rx.cond(
            TrustedCircleState.notifications.length() > 0,
            rx.el.div(
                rx.foreach(
                    TrustedCircleState.recent_notifications,
                    lambda n: notification_row(n, key=n["id"]),
                ),
                class_name="mt-3 flex flex-col gap-2.5",
            ),
            rx.el.p(
                "Nothing sent yet. During a serious intervention you can share the signals "
                "with your first contact — the message is simulated and never leaves this device.",
                class_name="mt-2 text-xs font-medium leading-relaxed text-indigo-200/55",
            ),
        ),
        class_name="mt-4 rounded-2xl border border-white/[0.07] bg-white/[0.02] p-4",
    )


def trusted_circle_panel() -> rx.Component:
    return rx.el.section(
        rx.el.div(
            rx.el.div(
                rx.icon("users-round", class_name="h-4 w-4 text-teal-300"),
                rx.el.span(
                    "Trusted circle",
                    class_name="text-[11px] font-semibold uppercase tracking-widest text-teal-200/80",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.span(
                f"{TrustedCircleState.contacts.length()} of {TrustedCircleState.max_contacts}",
                class_name="w-fit rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 text-[10px] font-semibold text-indigo-100/70",
            ),
            class_name="flex items-center justify-between gap-3",
        ),
        rx.el.p(
            "Up to three people who can be asked for a second opinion. The first contact "
            "receives a plain-language summary when Pause blocks something serious.",
            class_name="mt-3 text-sm font-medium leading-relaxed text-indigo-200/60",
        ),
        rx.cond(
            TrustedCircleState.has_contacts,
            rx.el.div(
                rx.foreach(
                    TrustedCircleState.contacts,
                    lambda c: contact_row(c, key=c["id"]),
                ),
                class_name="mt-5 flex flex-col gap-2.5",
            ),
            rx.el.div(
                rx.icon("user-round-plus", class_name="h-5 w-5 text-teal-300"),
                rx.el.p(
                    "No one in your circle yet.",
                    class_name="mt-2 text-sm font-semibold text-white",
                ),
                rx.el.p(
                    "Add someone you trust so Pause has a calm second opinion to offer.",
                    class_name="mt-1 text-xs font-medium text-indigo-200/55",
                ),
                class_name="mt-5 flex flex-col items-center rounded-2xl border border-white/[0.07] bg-white/[0.02] px-6 py-8 text-center",
            ),
        ),
        rx.cond(
            TrustedCircleState.can_add,
            add_contact_form(),
            rx.el.p(
                "Three contacts is the maximum — remove one to add someone else.",
                class_name="mt-4 text-xs font-medium text-indigo-200/50",
            ),
        ),
        notifications_block(),
        class_name="w-full rounded-3xl border border-white/10 bg-white/[0.03] p-6",
    )
