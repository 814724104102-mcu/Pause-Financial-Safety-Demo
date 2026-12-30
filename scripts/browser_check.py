from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path="/usr/bin/chromium", args=["--disable-dev-shm-usage"]
    )
    p = b.new_page(viewport={"width": 390, "height": 844})
    p.set_default_timeout(6000)
    p.on("pageerror", lambda e: print(str(e)[:130]))
    p.goto("http://localhost:3000", wait_until="domcontentloaded")
    p.wait_for_timeout(2200)
    p.get_by_text("Skip with sensible defaults").click()
    p.locator("summary").first.click()
    p.fill("[name=amount]", "25000")
    for key in ("urgent", "secret", "unknown", "irreversible"):
        p.check("[name=" + key + "]")
    p.get_by_text("Check payment", exact=True).click()
    p.wait_for_timeout(3000)
    assert p.get_by_text("Override locked", exact=True).is_disabled()
    assert p.locator("#pause-phone").bounding_box()["y"] < 200
    p.get_by_text("Keep me protected, close this").click()
    p.get_by_text(
        "New number claiming to be family in trouble", exact=True
    ).first.click()
    p.get_by_text("I checked using that official channel").click()
    assert p.get_by_text("Continue (locked)", exact=True).is_disabled()
    p.get_by_text("Continue anyway", exact=True).wait_for(timeout=18000)
    p.get_by_text("Stop, I'll check first", exact=True).click()
    p.get_by_text("Clear injected", exact=True).click()
    p.get_by_text("0 events in this session", exact=False).wait_for()
    print("Hard block, cooldown, stop and reset passed")
