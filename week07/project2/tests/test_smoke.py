import re

from playwright.sync_api import expect

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.cart_page import CartPage

STANDARD = ("standard_user", "secret_sauce")

def test_login_ok(page):
    LoginPage(page).open().login(*STANDARD)

    expect(page).to_have_url(re.compile(r"/inventory\.html"))
    expect(InventoryPage(page).items()).to_have_count(6)

def test_cart_has_item(page):
    LoginPage(page).open().login(*STANDARD)

    inv = InventoryPage(page)
    inv.add_to_cart("sauce-labs-backpack")
    expect(inv.badge()).to_have_text("1")

    inv.go_cart()      # ⚠️ 这一行有问题，见 4.5

    cart = CartPage(page)
    expect(page).to_have_url(re.compile(r"/cart\.html"))
    expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])
    expect(cart.quantities()).to_have_text(["1"])