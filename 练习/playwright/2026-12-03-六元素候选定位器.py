from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    p.selectors.set_test_id_attribute("data-test")   # ← 放在 launch 之前
    b = p.chromium.launch()

    # ---- 状态 1：登录失败（才有错误横幅）----
    page = b.new_page()
    page.goto("https://www.saucedemo.com/")
    page.get_by_placeholder("Username").fill("locked_out_user")
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.get_by_role("button", name="Login").click()

    # ---- 状态 2：登录成功（才有商品卡片 / 角标）----
    page2 = b.new_page()
    page2.goto("https://www.saucedemo.com/")
    page2.get_by_placeholder("Username").fill("standard_user")
    page2.get_by_placeholder("Password").fill("secret_sauce")
    page2.get_by_role("button", name="Login").click()
    
    cases = [
        ("1 用户名框 A", page.get_by_placeholder("Username")),
        ("1 用户名框 B", page.get_by_label("Username")),
        ("2 登录按钮 A", page.get_by_role("button", name="Login")),
        ("2 登录按钮 B", page.locator("#login-button")),
        ("3 商品卡片 A", page2.locator('[data-test="inventory-item"]')),
        ("3 商品卡片 B", page2.locator(".inventory_item")),
        ("4 错误横幅 A", page.get_by_role("alert")),
        ("4 错误横幅 B", page.locator('[data-test="error"]')),
        ("5 加购按钮 A", page2.locator('[data-test="add-to-cart-sauce-labs-backpack"]')),
        ("5 加购按钮 B", page2.get_by_role("button", name="Add to cart").first),
        ("6 购物车角标 A", page2.locator('[data-test="shopping-cart-badge"]')),
        ("6 购物车角标 B", page2.locator(".shopping_cart_badge")),
    ]
    for name, loc in cases:
        print(f"{name}  →  {loc.count()}")
    page2.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    print("6 角标 B（加购后） →", page2.get_by_test_id("shopping-cart-badge").count())   # 1 = 配置生效
    print("6 角标（locator 写法） →", page2.locator('[data-test="shopping-cart-badge"]').count())
    print("6 角标（test_id 写法） →", page2.get_by_test_id("shopping-cart-badge").count())
    b.close()