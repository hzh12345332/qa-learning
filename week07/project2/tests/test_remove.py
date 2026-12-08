from playwright.sync_api import expect

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.cart_page import CartPage

STANDARD = ("standard_user", "secret_sauce")

def test_remove_item(page):
    LoginPage(page).open().login(*STANDARD)

    inv = InventoryPage(page)
    inv.add_to_cart("sauce-labs-backpack")
    inv.go_cart()

    cart = CartPage(page)
    # 前置：车里是「这一件」，不是「有一件」
    expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])
    expect(cart.badge()).to_have_text("1")

    cart.remove("sauce-labs-backpack")

    # 结果：列表空 + 角标消失（两条独立证据）
    expect(cart.item_names()).to_have_count(0)
    expect(cart.badge()).to_have_count(0)