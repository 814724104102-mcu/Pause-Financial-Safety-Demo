"""Exercise the real local dashboard using synthetic bank data and a browser."""

import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect

from live.__main__ import create, bank


def check():
    sample = [
        dict(
            id=str(i),
            amount=25,
            merchant="<Test merchant>",
            currency="GBP",
            timestamp=100 + i,
        )
        for i in range(2)
    ]
    with (
        create() as server,
        patch.object(bank, "configured", return_value=True),
        patch.object(bank, "fetch", return_value=sample),
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(
            executable_path="/usr/bin/chromium", args=["--disable-dev-shm-usage"]
        )
        try:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(f"http://{server.host}/#{server.token}")
            page.fill("#message", "Please share your PIN immediately")
            expect(page.locator("#result")).to_contain_text("High concern")
            page.click("#payTab")
            page.fill("input[name=amount]", "5000")
            page.fill("input[name=merchant]", "Example")
            page.click("#payPane button")
            expect(page.locator("#result")).to_contain_text("Review")
            page.click("#toggle")
            expect(page.locator("#badge")).to_have_text("Starting")
            server.monitor.poll()
            expect(page.locator("article")).to_have_count(2, timeout=8000)
            expect(page.locator("article").first).to_contain_text("High concern")
            page.locator("article button").first.click()
            expect(page.locator("article").first).to_contain_text("Reviewed in Pause")
            page.set_viewport_size({"width": 360, "height": 780})
            assert page.evaluate("document.documentElement.scrollWidth<=360")
            page.click("#toggle")
            expect(page.locator("article")).to_have_count(0)
            assert not errors, errors
            print("Browser checks passed")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    check()
