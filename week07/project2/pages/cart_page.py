from base.base_page import BasePage


class CartPage(BasePage):
    PATH = "/cart.html"

    ITEM_NAME = '[data-test="inventory-item-name"]'
    QTY = '[data-test="item-quantity"]'
    CHECKOUT = '[data-test="checkout"]'
    CONTINUE = '[data-test="continue-shopping"]'

    def item_names(self):
        return self.loc(self.ITEM_NAME)

    def quantities(self):
        return self.loc(self.QTY)

    def go_checkout(self):
        self.click(self.CHECKOUT)
        return self

    def continue_shopping(self):
        self.click(self.CONTINUE)
        return self

    def badge(self):
        return self.loc('[data-test="shopping-cart-badge"]')

    def remove(self, slug):
        self.click(f'[data-test="remove-{slug}"]')
        return self