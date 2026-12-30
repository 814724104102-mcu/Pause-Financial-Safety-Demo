import reflex as rx
from app.states.guardian_state import GuardianState


def payment_check():
    return rx.el.details(
        rx.el.summary(
            "Try your own payment scenario",
            class_name="cursor-pointer font-semibold text-teal-200",
        ),
        rx.el.p(
            "Fictional amounts only. This server-side simulation cannot verify a recipient or move money.",
            class_name="my-3 text-sm text-indigo-100/75",
        ),
        rx.el.form(
            rx.el.label(
                "Amount in rupees",
                rx.el.input(
                    name="amount",
                    type="number",
                    min=1,
                    max=1000000,
                    required=True,
                    placeholder="e.g. 25000",
                    class_name="mt-2 block w-full rounded-xl bg-slate-900 p-3",
                ),
            ),
            *[
                rx.el.label(
                    rx.el.input(type="checkbox", name=key),
                    label,
                    class_name="flex items-center gap-2 cursor-pointer",
                )
                for key, label in [
                    ("urgent", "Pressure to act now"),
                    ("secret", "Asked to keep it secret"),
                    ("unknown", "Unverified recipient"),
                    ("irreversible", "Hard to reverse"),
                ]
            ],
            rx.el.button(
                "Check payment",
                type="submit",
                class_name="rounded-xl bg-teal-300 p-3 font-semibold text-slate-950 cursor-pointer",
            ),
            on_submit=GuardianState.check_payment,
            class_name="grid gap-3 text-sm text-indigo-50",
        ),
        class_name="mb-5 rounded-2xl border border-teal-300/25 bg-teal-300/5 p-4",
    )
