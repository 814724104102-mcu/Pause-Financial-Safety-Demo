from playwright.sync_api import sync_playwright, expect
import os, sys

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROME_BIN", "/usr/bin/chromium"))
    p = b.new_page(viewport={"width": 360, "height": 800})
    p.on("console", lambda msg: print("::notice::"+msg.text[:550].replace("\n"," ")) )
    p.on("pageerror", lambda e: print("::notice::",e))
    p.on("requestfailed", lambda r: print("::notice::",r.url, r.failure))
    if len(sys.argv) < 2:
        p.route(
            "https://test.local/",
            lambda r: r.fulfill(path="docs/index.html", content_type="text/html"),
        )
    response = p.goto(sys.argv[1] if len(sys.argv) > 1 else "https://test.local/")
    print("::notice::",response.status, p.url, p.title())
    p.set_default_timeout(45000)
    print("::notice::",p.locator("body").inner_text()[:120])
    if "External Content Notice" in p.title():
        print("::notice::"+p.locator("body").inner_text().replace("\n"," ")[:600])
        proceed = p.locator("button,a").filter(has_text="Continue").first
        proceed.click(timeout=12000)
    p.check("#sbConsent")
    print("::notice::Consent ready")
    p.click("#sbGrant")
    p.select_option("#sbInterval", "2")
    p.click("#sbStart")
    expect(p.locator("#sbFeed>[data-key]")).to_have_count(2)
    p.click("#sbPause")
    p.select_option("#sbScenario", "duplicate")
    p.click("#sbInject")
    p.click("[data-review]")
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.set_viewport_size({"width": 1280, "height": 900})
    p.click('a[href="#check"]')
    p.fill("#upiPane input[name=text]", "test@upi")
    p.click("#upiPane button")
    expect(p.locator("#result")).to_contain_text("recipient")
    print(p.locator("#result").inner_text())
    print("passed")
