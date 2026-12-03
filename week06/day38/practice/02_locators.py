"""Day38：8 种定位，在本地造的页面上一种一种打过去"""
from playwright.sync_api import sync_playwright

HTML = """
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>定位练习页</title></head>
<body>
  <h1>定位练习页</h1>

  <!-- 元素 A：按钮，同时具备 6 种可定位特征 -->
  <button id="login"
          class="btn primary"
          data-testid="login-btn"
          title="登录按钮">登录</button>

  <!-- 元素 B：输入框，有 label 和 placeholder -->
  <label for="user">用户名</label>
  <input id="user" placeholder="请输入用户名">

  <input id="pwd" placeholder="请输入密码">

  <!-- 元素 C：图片，有 alt -->
  <img alt="商品图" width="40" height="40"
       src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7">
</body>
</html>
"""

LOOKALIKE = """
<!doctype html><html lang="zh-CN"><body>
  <div class="label">用户名</div>       <!-- 视觉上像标签，其实只是个 div -->
  <input id="u1" placeholder="请输入用户名">
</body></html>
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page1 = browser.new_page()  # 多开一个标签页，看看定位器是否跨页
    page.set_content(HTML)      # 直接把 HTML 塞进页面，不联网
    page1.set_content(LOOKALIKE)

    cases = [
        # (说明, 定位器)
        ("1 role",        page.get_by_role("button", name="登录")),
        ("2 label",       page.get_by_label("用户名")),
        ("3 placeholder", page.get_by_placeholder("请输入用户名")),
        ("4 text",        page.get_by_text("登录")),
        ("5 alt_text",    page.get_by_alt_text("商品图")),
        ("6 title",       page.get_by_title("登录按钮")),
        ("7 test_id",     page.get_by_test_id("login-btn")),
        ("8 css",         page.locator("#login")),
        ("8-xpath",      page.locator("//button[@id='login']")),
    ]

    # ── 实验 1：9 种定位（循环，跑 9 次）──
    for name, loc in cases:
        n = loc.count()
        tag = loc.first.evaluate("el => el.tagName") if n else "-"
        print(f"{name:14} 命中 {n} 个  标签 {tag}")

    # ── 实验 2：假标签（跑一次）──
    print("label：", page1.get_by_label("用户名").count())   # 0
    print("text ：", page1.get_by_text("用户名").count())    # 1

    # ── 实验 3：6 个同名按钮 → 必须放最后，因为它会覆盖 page 的页面 ──
    page.set_content("<button>删除</button>" * 6)
    print("同名按钮个数：", page.get_by_role("button", name="删除").count())   # 6

    try:
        page.get_by_role("button", name="删除").click()
    except Exception as e:
        print("\n=== strict 报错原文 ===")
        print(type(e).__name__)
        print(str(e)[:800])

    browser.close()




