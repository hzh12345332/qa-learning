"""Day41 复现两个坑（笔记 §4.1 / §4.2 的证据来源）

  坑 4.1  data-test="open-menu" 挂在一个 <img> 上 → 点不动
  坑 4.2  force=True 跳过可操作性检查 → 菜单没滑进视口就点，报 outside of the viewport

跑法：
    cd /d/work/qa-learning/week07/day41/practice
    python 01_why_force_is_bad.py

判据（跑完必须看到这三个）：
    1. open-menu 的 tagName 是 IMG，而 #react-burger-menu-btn 是 BUTTON
    2. 直接点 img → TimeoutError，日志里有 "intercepts pointer events"
    3. 菜单刚打开时 logout 的 x 是负数，但 is_visible() 仍然返回 True
"""
from playwright.sync_api import sync_playwright

BASE = "https://www.saucedemo.com"


def login(page):
    page.goto(BASE)
    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()
    page.wait_for_url("**/inventory.html")


def head(err, n=3):
    """只打印报错的关键几行，别刷屏"""
    return " / ".join(str(err).strip().splitlines()[-n:])


with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    login(page)

    print("=== 实验 0：结构证据（为什么点不动）===")
    img = page.locator('[data-test="open-menu"]')
    print("  data-test=open-menu 的 tagName :", img.evaluate("e => e.tagName"))
    print("  它的父元素 tagName            :", img.evaluate("e => e.parentElement.tagName"))
    print("  它的父元素 id                 :", repr(img.evaluate("e => e.parentElement.id")))
    btn = page.locator("#react-burger-menu-btn")
    print("  #react-burger-menu-btn tagName:", btn.evaluate("e => e.tagName"))
    print("  #react-burger-menu-btn 文本   :", repr(btn.inner_text()))

    print("\n=== 实验 1：直接点 data-test=open-menu（预期超时）===")
    try:
        img.click(timeout=5000)
        print("  ！！ 居然点开了 —— 和笔记说的不一样")
    except Exception as e:
        print("  预期报错:", type(e).__name__)
        print("  关键行  :", head(e))

    print("\n=== 实验 2：改点 #react-burger-menu-btn（预期成功）===")
    btn.click()
    print("  成功点开菜单")

    print("\n=== 实验 3：菜单刚打开时 logout 的坐标 ===")
    logout = page.locator('[data-test="logout-sidebar-link"]')
    print("  bounding_box:", logout.bounding_box())
    print("  is_visible() =", logout.is_visible())

    print("\n=== 实验 4：logout.click(force=True)（预期 outside viewport）===")
    try:
        logout.click(force=True, timeout=5000)
        print("  ！！ force 点成功了 —— 这次没触发")
    except Exception as e:
        print("  预期报错:", type(e).__name__)
        print("  关键行  :", head(e))

    print("\n=== 实验 5：logout.click() 不加 force（预期成功）===")
    try:
        logout.click(timeout=15000)
        print("  成功登出，URL:", page.url)
    except Exception as e:
        print("  报错:", type(e).__name__, head(e))

    b.close()
