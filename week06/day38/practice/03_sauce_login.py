"""Day38：在 saucedemo 上对比 8 种定位的真实命中率"""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # ① 默认配置：找 data-testid
    page = browser.new_page()
    page.goto("https://www.saucedemo.com/")
    print("== 默认 test_id（找 data-testid）==")
    print("count:", page.get_by_test_id("login-button").count())   # 0

    # ② 改配置：这个站点的测试属性叫 data-test
    #    配置类的东西在开页面前定好，别依赖"后面设也能生效"
    p.selectors.set_test_id_attribute("data-test")
    page2 = browser.new_page()
    page2.goto("https://www.saucedemo.com/")
    print("== 改成 data-test 之后 ==")
    print("count:", page2.get_by_test_id("login-button").count())  # 1

    browser.close()