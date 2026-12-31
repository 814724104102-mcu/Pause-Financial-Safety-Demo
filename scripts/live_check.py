"""Exercise the real local dashboard using synthetic bank data and a browser."""

import threading
import time
import secrets
import os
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
    feed_key = secrets.token_urlsafe(32)
    with (
        patch.dict(
            os.environ,
            PAUSE_FEED_KEY=feed_key,
            PAUSE_FEED_SCOPE="account_A",
            PAUSE_FEED_UNTIL=str(int(time.time()) + 300),
        ),
        create() as server,
        patch.object(bank, "configured", return_value=True),
        patch.object(bank, "fetch", return_value=sample),
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME_BIN", "/usr/bin/chromium"),
            args=["--disable-dev-shm-usage"],
        )
        try:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(f"http://{server.host}/#{server.token}")
            page.fill("#upiPane input[name=name]", "Books")
            page.fill("#upiPane input[name=amount]", "50")
            import io
            from PIL import Image
            import zxingcpp as z

            qr = z.write_barcode_to_image(
                z.create_barcode(
                    "upi://pay?pa=store@upi&pn=Stationery&am=500&cu=INR",
                    z.BarcodeFormat.QRCode,
                ),
                scale=8,
            )
            raw = io.BytesIO()
            Image.frombytes("L", memoryview(qr).shape[::-1], bytes(qr)).save(
                raw, format="PNG"
            )
            page.set_input_files(
                "#qr", dict(name="qr.png", mimeType="image/png", buffer=raw.getvalue())
            )
            expect(page.locator("#result")).to_contain_text("Mismatch")
            expect(page.locator("#ack")).to_be_disabled()
            page.click("#linkTab")
            page.fill("#linkPane input", "http://upi-verify.example/install.apk")
            page.click("#linkPane button")
            expect(page.locator("#result")).to_contain_text("High concern")
            page.click("#textTab")
            page.fill("#message", "Please share your PIN immediately")
            expect(page.locator("#result")).to_contain_text("High concern")
            page.click("#payTab")
            page.fill("#payPane input[name=amount]", "150000")
            page.fill("input[name=merchant]", "Example")
            page.click("#payPane button")
            expect(page.locator("#result")).to_contain_text(
                "Above your personal threshold"
            )
            page.set_input_files(
                "#csv",
                dict(
                    name="statement.csv",
                    mimeType="text/csv",
                    buffer=b"Date,Time,Description,Debit,Reference\n15/05/2026,10:10,Shop,200,A\n15/05/2026,10:11,Shop,200,B",
                ),
            )
            page.click("#load")
            expect(page.locator("#flags")).to_have_text("1")
            page.click("#forget")
            expect(page.locator("#inFeed article")).to_have_count(0)
            page.fill("#person [name=alias]", "Friend")
            page.fill("#person [name=phone]", "9999999999")
            page.check("#person [type=checkbox]")
            page.click("#person button")
            expect(page.locator("#people")).to_contain_text("Draft SMS")
            page.click("#people button")
            page.select_option("#language", "ta")
            expect(page.locator("#guide")).to_contain_text("பணம்")
            with page.expect_download() as download:
                page.click("#download")
            assert download.value.suggested_filename == "pause-incident.txt"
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
            page.check("#consent")
            page.click("#enableFeed")
            expect(page.locator("#feedStatus")).to_contain_text("Listening")
            for i in range(2):
                server.monitor.receive(
                    "Bearer " + feed_key,
                    dict(
                        scope="account_A",
                        type="posted_debit",
                        currency="INR",
                        merchant="Shop",
                        timestamp=int(time.time()),
                        amount_paise=35000,
                        id=f"example_{i}",
                    ),
                )
            expect(page.locator("#flags")).to_have_text("1", timeout=8000)
            page.click("#forget")
            expect(page.locator("#feedStatus")).to_contain_text("Access ended")
            expect(page.locator("#count")).to_have_text("0")
            page.click("#quit")
            expect(page.locator("body")).to_contain_text("Session closed")
            assert not errors, errors
            print("Browser checks passed")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    check()
