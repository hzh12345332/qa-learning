"""Day39：故意失败一次，并把整个过程录成 trace"""
from playwright.sync_api import sync_playwright, expect

URL = "https://www.saucedemo.com/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context()

    # ① 开录（必须在 new_page 之前）
    ctx.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = ctx.new_page()
    page.goto(URL)
    page.get_by_placeholder("Username").fill("performance_glitch_user")
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()

    try:
        # ② 故意写一条"等不到"的断言：商品只有 6 个
        expect(page.locator('[data-test="inventory-item"]')).to_have_count(99)
    except AssertionError as e:
        print("预期中的失败：", str(e).splitlines()[0])
        page.screenshot(path="fail-fullpage.png", full_page=True)
    finally:
        # ③ 收工：把 trace 落盘（成功失败都要停，否则录了个空）
        ctx.tracing.stop(path="trace.zip")
        print("trace 已保存：trace.zip")

    ctx.close()
    browser.close()