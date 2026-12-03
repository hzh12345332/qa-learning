"""诊断：点了 Login 之后到底发生了什么"""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, slow_mo=300)   # 看得见，慢动作
    page = b.new_page()

    page.goto("https://www.saucedemo.com/")
    page.get_by_placeholder("Username").fill("standard_user")
    page.get_by_placeholder("Password").fill("secret_sauce")

    print("填完后 Username 框里的值：",
          page.get_by_placeholder("Username").input_value())
    print("填完后 Password 框里的值：",
          page.get_by_placeholder("Password").input_value())

    page.get_by_role("button", name="Login").click()
    page.wait_for_timeout(5000)                  # 只为让你看清，正式代码不这么写

    print("URL   :", page.url)
    print("标题  :", page.title())
    alert = page.get_by_role("alert")
    print("横幅  :", alert.inner_text() if alert.count() else "无")
    print("商品数:", page.locator('[data-test="inventory-item"]').count())

    b.close()