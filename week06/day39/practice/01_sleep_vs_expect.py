"""Day39 实验：硬等 1 秒 vs expect 等到条件成立"""
import time

from playwright.sync_api import sync_playwright, expect

URL = "https://www.saucedemo.com/"


def login(page, user):
    page.goto(URL)
    page.get_by_placeholder("Username").fill(user)
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- 实验一：硬等 1 秒 ----------
    ctx = browser.new_context()
    page = ctx.new_page()
    login(page, "performance_glitch_user")

    t0 = time.time()
    page.wait_for_timeout(1000)
    n = page.locator('[data-test="inventory-item"]').count()
    print(f"硬等 1000ms → 商品数 {n}，**这一步实际耗时 {time.time() - t0:.1f}s")
    #print(f"不等直接 count → {n}，耗时 {time.time() - t0:.1f}s")
    ctx.close()

    # ---------- 实验二：expect 等到条件成立 ----------
    ctx = browser.new_context()
    page = ctx.new_page()
    login(page, "performance_glitch_user")

    t0 = time.time()
    expect(page.locator('[data-test="inventory-item"]')).to_have_count(6, timeout=30_000)  # 等到 6 个
    print(f"expect 等到 6 个，耗时 {time.time() - t0:.1f}s")
    ctx.close()

    # ---------- 实验三：硬等 5 秒，只是"猜得更大一点" ----------
    ctx = browser.new_context()
    page = ctx.new_page()
    login(page, "performance_glitch_user")

    t0 = time.time()
    page.wait_for_timeout(6000)                       # 猜 5 秒够不够
    n = page.locator('[data-test="inventory-item"]').count()
    print(f"硬等 6000ms 后，商品数 = {n}，白等了 {time.time() - t0:.1f}s")

    browser.close()