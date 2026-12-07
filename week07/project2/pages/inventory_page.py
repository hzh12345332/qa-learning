from base.base_page import BasePage


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    ITEM = '[data-test="inventory-item"]'
    ITEM_NAME = '[data-test="inventory-item-name"]'
    CART_LINK = '[data-test="shopping-cart-link"]'
    BADGE = '[data-test="shopping-cart-badge"]'

    # ⚠️ 实测：data-test="open-menu" 挂在一个 <img> 上，点不动。
    #    真正可点的是它的父级 button，而这个 button 没有 data-test，只有 id。
    MENU_BTN = "#react-burger-menu-btn"
    LOGOUT = '[data-test="logout-sidebar-link"]'

    def open(self):
        return self.goto(self.PATH)

    # —— 元素：返回 locator，让测试用 expect 断言（自带重试）——
    def items(self):
        return self.loc(self.ITEM)

    def item_names(self):
        return self.loc(self.ITEM_NAME)

    def badge(self):
        return self.loc(self.BADGE)

    # —— 动作 ——
    def add_to_cart(self, slug):
        self.click(f'[data-test="add-to-cart-{slug}"]')
        return self

    def go_cart(self):
        self.click(self.CART_LINK)
        return self

    def open_menu(self):
        self.click(self.MENU_BTN)
        return self

    def logout(self):
        self.open_menu()
        self.click(self.LOGOUT)
        return self