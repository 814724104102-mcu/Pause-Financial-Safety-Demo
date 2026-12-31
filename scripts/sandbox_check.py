"""Exercise the authenticated sandbox stream in Chromium."""

import os
import threading

from playwright.sync_api import expect, sync_playwright

from live.__main__ import create


def check():
    with create() as server, sync_playwright() as pw:
        for target in (server.serve_forever, server.monitor.sweep):
            threading.Thread(target=target, daemon=True).start()
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME_BIN", "/usr/bin/chromium"),
            args=["--disable-dev-shm-usage"],
        )
        errors = []
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 960})
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.set_default_timeout(7000)
            page.goto(f"http://{server.host}/#{server.token}")
            page.click('a[href="#sandbox"]')
            expect(page.locator("#sbGrant")).to_be_disabled()
            page.select_option("#sbAccount", "family")
            page.check("#sbConsent")
            page.click("#sbGrant")
            page.select_option("#sbInterval", "2")
            page.click("#sbStart")
            entries = page.locator("#sbFeed > [data-key]")
            expect(entries).to_have_count(2)
            page.click("#sbPause")
            page.select_option("#sbScenario", "duplicate")
            page.click("#sbInject")
            expect(entries).to_have_count(4)
            review = page.locator("[data-review]")
            expect(review).to_have_count(1)
            if os.getenv("SANDBOX_SCREENSHOT"):
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=os.environ["SANDBOX_SCREENSHOT"], full_page=True)
            page.set_viewport_size({"width": 360, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            review.click()
            expect(review).to_have_count(0)
            page.click('a[href="#check"]')
            expect(page.locator("#sandbox")).to_be_hidden()
            page.click('a[href="#sandbox"]')
            expect(entries).to_have_count(4)
            page.click("#sbRevoke")
            expect(entries).to_have_count(0)
            expect(page.locator("#sbConsent")).not_to_be_checked()
            page.click('a[href="#check"]')
            page.route("**/sandbox/stream", lambda route: route.abort())
            page.click('a[href="#sandbox"]')
            expect(page.locator("#sbOpen")).to_be_visible()
            server.monitor.action(
                "/sandbox/grant", {"account": "campus", "consent": True}
            )
            expect(page.locator("#sbLinked")).to_contain_text("Campus wallet")
            assert not errors, errors
            print("Sandbox browser check passed")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    check()
