from base.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/"

    USERNAME = '[data-test="username"]'
    PASSWORD = '[data-test="password"]'
    LOGIN_BTN = '[data-test="login-button"]'
    ERROR = '[data-test="error"]'

    def open(self):
        return self.goto(self.PATH)

    def login(self, user, password):
        self.fill(self.USERNAME, user)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)
        return self

    def error_text(self):
        return self.text_of(self.ERROR)