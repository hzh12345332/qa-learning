"""Day38 第一个脚本：只为看清 browser / context / page 三层"""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # ① browser：真浏览器进程（一个进程里可以开很多个"独立身份"）
    browser = p.chromium.launch(headless=True, slow_mo=300)

    # ② context：一个隔离的浏览器身份（cookie / 缓存 / localStorage 各自独立）
    context = browser.new_context()

    # ③ page：一个标签页
    page = context.new_page()

    page.goto("https://www.saucedemo.com/")
    print("标题：", page.title())
    print("网址：", page.url)

    page.wait_for_timeout(3000)   # 只为了让你看见，正式代码不这么写

    context.close()
    browser.close()