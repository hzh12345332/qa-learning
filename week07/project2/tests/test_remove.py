from playwright.sync_api import expect

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.cart_page import CartPage

STANDARD = ("standard_user", "secret_sauce")

def test_remove_item(page):
    LoginPage(page).open().login(*STANDARD)          # 用标准账号登录

    inv = InventoryPage(page)
    inv.add_to_cart("sauce-labs-backpack")            # 把「Sauce Labs Backpack」加入购物车
    inv.go_cart()                                     # 打开购物车页面

    cart = CartPage(page)
    # 前置：车里是「这一件」，不是「有一件」
    expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])   # 判断车里是这一件
    expect(cart.badge()).to_have_text("1")                            # 判断角标是 1

    cart.remove("sauce-labs-backpack")                # 把这一件移除

    # 结果：列表空 + 角标消失（两条独立证据）
    expect(cart.item_names()).to_have_count(0)        # 判断列表空了
    expect(cart.badge()).to_have_count(0)             # 判断角标归零