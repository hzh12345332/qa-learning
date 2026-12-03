"""B2：同一个输入框，7 种定位各打到谁"""

from playwright.sync_api import sync_playwright


def describe(loc):
    """命中 0 个返回 '-'，否则描述第一个元素"""
    if loc.count() == 0:
        return "-"
    return loc.first.evaluate("""el => {
        const p = el.getAttribute('placeholder');
        return el.tagName + ' | placeholder=' + (p === null ? '无' : p);
    }""")


with sync_playwright() as p:
    b = p.chromium.launch(headless=False, slow_mo=200)
    page = b.new_page()
    page.goto("https://www.saucedemo.com/")

    cases = [
        ("1 role       ", page.get_by_role("textbox", name="Username")),
        ("2 label      ", page.get_by_label("Username")),
        ("3 placeholder", page.get_by_placeholder("Username")),
        ("4 text       ", page.get_by_text("Username")),
        ("8 css  #id   ", page.locator("#user-name")),
        ("8 css  class ", page.locator(".form_input")),
        ("8 xpath      ", page.locator("//input[@id='user-name']")),
    ]
    for name, loc in cases:
        print(f"{name} 命中 {loc.count()} 个  → {describe(loc)}")

    b.close()
