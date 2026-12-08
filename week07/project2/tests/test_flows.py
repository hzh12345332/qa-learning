import re

from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

BASE = "https://www.saucedemo.com"
STANDARD = ("standard_user", "secret_sauce")
LOCKED = ("locked_out_user", "secret_sauce")


def test_01_login_ok(page):
    LoginPage(page).open().login(*STANDARD)

    expect(page).to_have_url(re.compile(r"/inventory\.html"))
    expect(InventoryPage(page).items()).to_have_count(6)


def test_02_login_locked(page):
    login = LoginPage(page).open()
    login.login(*LOCKED)

    expect(login.error()).to_contain_text("Sorry, this user has been locked out")
    expect(login.login_button()).to_be_visible()
    expect(page).to_have_url(BASE + "/")


def test_03_add_to_cart(page):
    LoginPage(page).open().login(*STANDARD)

    inv = InventoryPage(page)
    inv.add_to_cart("sauce-labs-backpack")

    expect(inv.badge()).to_have_text("1")


def test_04_cart_contents(page):
    LoginPage(page).open().login(*STANDARD)

    inv = InventoryPage(page)
    inv.add_to_cart("sauce-labs-backpack")
    inv.go_cart()

    cart = CartPage(page)
    expect(page).to_have_url(re.compile(r"/cart\.html"))
    expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])
    expect(cart.quantities()).to_have_text(["1"])


def test_05_logout(page):
    LoginPage(page).open().login(*STANDARD)

    InventoryPage(page).logout()

    expect(page).to_have_url(BASE + "/")
    expect(LoginPage(page).login_button()).to_be_visible()