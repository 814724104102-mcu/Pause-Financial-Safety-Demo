from datetime import datetime
from typing import Any, TypedDict

import reflex as rx

MAX_CONTACTS = 3


class Contact(TypedDict):
    id: str
    name: str
    relation: str
    channel: str
    initials: str


class CircleNotification(TypedDict):
    id: str
    contact: str
    channel: str
    scenario: str
    headline: str
    amount: str
    time: str
    status: str


DEFAULT_CONTACTS: list[Contact] = [
    {
        "id": "c1",
        "name": "Priya (daughter)",
        "relation": "Daughter",
        "channel": "SMS",
        "initials": "PR",
    },
]


class TrustedCircleState(rx.State):
    """Up to three trusted contacts and the mocked notifications sent to them."""

    contacts: list[Contact] = DEFAULT_CONTACTS
    primary_id: str = "c1"
    notifications: list[CircleNotification] = []
    relation_options: list[str] = [
        "Daughter",
        "Son",
        "Spouse",
        "Sibling",
        "Friend",
        "Neighbour",
    ]
    channel_options: list[str] = ["SMS", "WhatsApp", "Phone call", "Email"]

    @rx.var
    def slots_left(self) -> int:
        return MAX_CONTACTS - len(self.contacts)

    @rx.var
    def can_add(self) -> bool:
        return len(self.contacts) < MAX_CONTACTS

    @rx.var
    def has_contacts(self) -> bool:
        return len(self.contacts) > 0

    @rx.var
    def max_contacts(self) -> int:
        return MAX_CONTACTS

    @rx.var
    def primary_name(self) -> str:
        for c in self.contacts:
            if c["id"] == self.primary_id:
                return c["name"]
        return "no trusted contact yet"

    @rx.var
    def primary_channel(self) -> str:
        for c in self.contacts:
            if c["id"] == self.primary_id:
                return c["channel"]
        return ""

    @rx.var
    def recent_notifications(self) -> list[CircleNotification]:
        return list(reversed(self.notifications))

    def _initials(self, name: str) -> str:
        cleaned = name.strip()
        if not cleaned:
            return "TC"
        parts = [p for p in cleaned.split(" ") if p]
        if len(parts) > 1:
            return f"{parts[0][0]}{parts[1][0]}".upper()
        return parts[0][:2].upper()

    @rx.event
    def add_contact(self, form_data: dict[str, Any]):
        if len(self.contacts) >= MAX_CONTACTS:
            return rx.toast(
                "Trusted Circle already has three contacts.",
                duration=3500,
                close_button=True,
            )
        name = str(form_data.get("name", "")).strip()
        if not name:
            return rx.toast(
                "Add a name for your trusted contact.",
                duration=3000,
                close_button=True,
            )
        relation = str(form_data.get("relation", "") or "Friend")
        channel = str(form_data.get("channel", "") or "SMS")
        new_id = f"c{datetime.now().strftime('%H%M%S%f')}"
        self.contacts.append(
            {
                "id": new_id,
                "name": name,
                "relation": relation,
                "channel": channel,
                "initials": self._initials(name),
            }
        )
        if self.primary_id == "":
            self.primary_id = new_id
        return rx.toast(
            f"{name} added to your Trusted Circle.",
            duration=3500,
            close_button=True,
        )

    @rx.event
    def remove_contact(self, contact_id: str):
        self.contacts = [c for c in self.contacts if c["id"] != contact_id]
        if self.primary_id == contact_id:
            self.primary_id = self.contacts[0]["id"] if self.contacts else ""

    @rx.event
    def set_primary(self, contact_id: str):
        self.primary_id = contact_id

    def _record(self, scenario: str, headline: str, amount: str) -> str:
        """Log a mocked notification and return the contact name used."""
        contact = None
        for c in self.contacts:
            if c["id"] == self.primary_id:
                contact = c
        if contact is None and self.contacts:
            contact = self.contacts[0]
            self.primary_id = contact["id"]
        if contact is None:
            return ""
        self.notifications.append(
            {
                "id": f"{contact['id']}-{len(self.notifications)}",
                "contact": contact["name"],
                "channel": contact["channel"],
                "scenario": scenario,
                "headline": headline,
                "amount": amount,
                "time": datetime.now().strftime("%H:%M:%S"),
                "status": "delivered (simulated)",
            }
        )
        return contact["name"]

    @rx.event
    def clear_notifications(self):
        self.notifications = []

    @rx.event
    def reset_circle(self):
        self.contacts = list(DEFAULT_CONTACTS)
        self.primary_id = "c1"
        self.notifications = []
