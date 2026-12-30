import reflex as rx

from app.pages.home import home_page


def index() -> rx.Component:
    return home_page()


app = rx.App(
    theme=rx.theme(appearance="light"),
    stylesheets=["/firewall.css"],
)
app.add_page(index, route="/", title="Pause · Financial safety simulator")
