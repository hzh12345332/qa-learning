"""验证推断：login() 返回的时机，决定「睡 1 秒后能不能拿到 6」"""
import time

from playwright.sync_api import sync_playwright

URL = "https://www.saucedemo.com/"


def login(page, user):
    page.goto(URL)
    page.get_by_placeholder("Username").fill(user)
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()


with sync_playwright() as p:
    browser = p.chromium.launch()

    print(f"{'次':>2}  {'login耗时':>9}  {'睡1s后商品数':>12}  {'count耗时':>9}")
    for i in range(1, 6):
        ctx = browser.new_context()
        page = ctx.new_page()

        t0 = time.time()
        login(page, "performance_glitch_user")
        t_login = time.time() - t0

        page.wait_for_timeout(1000)

        t1 = time.time()
        n = page.locator('[data-test="inventory-item"]').count()
        t_count = time.time() - t1

        print(f"{i:>2}  {t_login:>8.1f}s  {n:>12}  {t_count:>8.1f}s")
        ctx.close()

    browser.close()