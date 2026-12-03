"""Day38：3 条 saucedemo 用例（逐条隔离，挂了不中断，留截图）"""
from playwright.sync_api import sync_playwright, expect

import re

BASE = "https://www.saucedemo.com/"
expect.set_options(timeout=15_000)     # 公网慢，默认 5s 有点紧


def login(page, username, password):
    page.goto(BASE)
    page.get_by_placeholder("Username").fill(username)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()


def case1(page):
    login(page, "standard_user", "secret_sauce")
    expect(page).to_have_url(re.compile(r"/inventory\.html"))
    expect(page.locator('[data-test="inventory-item"]')).to_have_count(6)


def case2(page):
    login(page, "locked_out_user", "secret_sauce")
    expect(page.get_by_role("alert")).to_contain_text(
        "Epic sadface: Sorry, this user has been locked out."
    )


def case3(page):
    login(page, "standard_user", "secret_sauce")
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator('[data-test="shopping-cart-badge"]')).to_have_text("1")


with sync_playwright() as p:
    browser = p.chromium.launch()

    for n, fn in [(1, case1), (2, case2), (3, case3)]:
        ctx = browser.new_context()
        page = ctx.new_page()
        try:
            fn(page)
            print(f"用例 {n} ✅ 通过")
        except Exception as e:
            first = str(e).strip().splitlines()[0]
            print(f"用例 {n} ❌ {type(e).__name__}: {first}")
            page.screenshot(path=f"fail-case{n}.png", full_page=True)
        finally:
            ctx.close()

    browser.close()
