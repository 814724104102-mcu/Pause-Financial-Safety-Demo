from typing import TypedDict

import reflex as rx


class NavTab(TypedDict):
    key: str
    label: str
    icon: str


class Message(TypedDict):
    id: str
    sender: str
    initials: str
    preview: str
    time: str
    unread: bool
    verified: bool


class HistoryItem(TypedDict):
    id: str
    title: str
    domain: str
    time: str
    icon: str


class Payment(TypedDict):
    id: str
    payee: str
    handle: str
    amount: str
    note: str
    time: str
    direction: str


class CallItem(TypedDict):
    id: str
    name: str
    number: str
    kind: str
    time: str
    duration: str


class ScanItem(TypedDict):
    id: str
    merchant: str
    amount: str
    time: str
    place: str


class DeviceState(rx.State):
    """Simulated device hub: navigation and benign seeded content."""

    active_tab: str = "messages"

    tabs: list[NavTab] = [
        {"key": "messages", "label": "Messages", "icon": "message-square"},
        {"key": "browser", "label": "Browser", "icon": "globe"},
        {"key": "pay", "label": "Pay", "icon": "indian-rupee"},
        {"key": "calls", "label": "Calls", "icon": "phone"},
        {"key": "scan", "label": "QR Scan", "icon": "scan-line"},
    ]

    messages: list[Message] = [
        {
            "id": "m1",
            "sender": "Amma",
            "initials": "AM",
            "preview": "Reached home safely. Did you eat lunch?",
            "time": "9:12 AM",
            "unread": True,
            "verified": True,
        },
        {
            "id": "m2",
            "sender": "MetroCard",
            "initials": "MC",
            "preview": "Recharge of ₹200 successful. Balance ₹412.",
            "time": "8:47 AM",
            "unread": False,
            "verified": True,
        },
        {
            "id": "m3",
            "sender": "Rohit (Flatmate)",
            "initials": "RO",
            "preview": "Sent you my share for the electricity bill.",
            "time": "Yesterday",
            "unread": False,
            "verified": True,
        },
        {
            "id": "m4",
            "sender": "BlueLeaf Grocers",
            "initials": "BG",
            "preview": "Your order #48219 is out for delivery.",
            "time": "Yesterday",
            "unread": False,
            "verified": True,
        },
        {
            "id": "m5",
            "sender": "Dr. Nair Clinic",
            "initials": "DN",
            "preview": "Appointment confirmed for Friday, 6:30 PM.",
            "time": "Mon",
            "unread": False,
            "verified": True,
        },
    ]

    history: list[HistoryItem] = [
        {
            "id": "h1",
            "title": "Weather — 7 day forecast",
            "domain": "weatherly.in",
            "time": "9:05 AM",
            "icon": "cloud-sun",
        },
        {
            "id": "h2",
            "title": "Running shoes under ₹4,000",
            "domain": "shopmart.in",
            "time": "8:30 AM",
            "icon": "shopping-bag",
        },
        {
            "id": "h3",
            "title": "Paneer butter masala recipe",
            "domain": "spicebook.com",
            "time": "Yesterday",
            "icon": "utensils",
        },
        {
            "id": "h4",
            "title": "Metro line 3 timings",
            "domain": "citymetro.gov.in",
            "time": "Yesterday",
            "icon": "train-front",
        },
    ]

    payments: list[Payment] = [
        {
            "id": "p1",
            "payee": "BlueLeaf Grocers",
            "handle": "blueleaf@okbank",
            "amount": "₹640",
            "note": "Weekly groceries",
            "time": "Today, 8:58 AM",
            "direction": "out",
        },
        {
            "id": "p2",
            "payee": "Rohit Menon",
            "handle": "rohit.m@upi",
            "amount": "₹1,250",
            "note": "Electricity bill share",
            "time": "Yesterday",
            "direction": "in",
        },
        {
            "id": "p3",
            "payee": "Chai Corner",
            "handle": "chaicorner@okbank",
            "amount": "₹90",
            "note": "Morning chai",
            "time": "Yesterday",
            "direction": "out",
        },
        {
            "id": "p4",
            "payee": "CityMetro",
            "handle": "citymetro@upi",
            "amount": "₹200",
            "note": "Card recharge",
            "time": "Mon",
            "direction": "out",
        },
    ]

    calls: list[CallItem] = [
        {
            "id": "c1",
            "name": "Amma",
            "number": "+91 98••• ••210",
            "kind": "incoming",
            "time": "9:10 AM",
            "duration": "6m 12s",
        },
        {
            "id": "c2",
            "name": "Rohit Menon",
            "number": "+91 90••• ••884",
            "kind": "outgoing",
            "time": "Yesterday",
            "duration": "1m 40s",
        },
        {
            "id": "c3",
            "name": "Dr. Nair Clinic",
            "number": "+91 44••• ••100",
            "kind": "incoming",
            "time": "Mon",
            "duration": "2m 05s",
        },
        {
            "id": "c4",
            "name": "Unknown",
            "number": "+91 80••• ••472",
            "kind": "missed",
            "time": "Mon",
            "duration": "—",
        },
    ]

    scans: list[ScanItem] = [
        {
            "id": "s1",
            "merchant": "Chai Corner",
            "amount": "₹90",
            "time": "Yesterday, 7:40 AM",
            "place": "Anna Nagar",
        },
        {
            "id": "s2",
            "merchant": "BlueLeaf Grocers",
            "amount": "₹640",
            "time": "Today, 8:58 AM",
            "place": "Kodambakkam",
        },
        {
            "id": "s3",
            "merchant": "Metro Parking",
            "amount": "₹30",
            "time": "Mon, 6:15 PM",
            "place": "Egmore",
        },
    ]

    @rx.var
    def unread_count(self) -> int:
        return len([m for m in self.messages if m["unread"]])

    @rx.var
    def active_label(self) -> str:
        for tab in self.tabs:
            if tab["key"] == self.active_tab:
                return tab["label"]
        return "Messages"

    @rx.event
    def set_tab(self, key: str):
        self.active_tab = key

    @rx.event
    def open_message(self, message_id: str):
        self.messages = [
            {**m, "unread": False} if m["id"] == message_id else m
            for m in self.messages
        ]
