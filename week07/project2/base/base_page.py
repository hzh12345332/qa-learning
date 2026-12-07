from config import settings


class BasePage:
    """所有页面的父类：只放「任何页面都有的动作」，不含业务元素。"""

    PATH = "/"

    def __init__(self, page):
        self.page = page

    def goto(self, path=None):
        """跳转到页面，path 可选，默认用类的 PATH"""
        self.page.goto(settings.BASE_URL + (path or self.PATH))
        return self

    def click(self, selector):
        """点击元素，返回 self 方便链式调用"""
        self.page.locator(selector).click()
        return self

    def fill(self, selector, text):
        """填充文本，返回 self 方便链式调用"""
        self.page.locator(selector).fill(text)
        return self

    def loc(self, selector):
        """返回 locator —— 交给测试去 expect（自带重试）"""
        return self.page.locator(selector)

    def text_of(self, selector):
        """立即取值：页面已渲染完才可靠，断言请用 loc() + expect"""
        return self.page.locator(selector).inner_text()

    def count_of(self, selector):
        """立即取数量：**此刻快照**，刚跳转时可能还是 0"""
        return self.page.locator(selector).count()

    def screenshot(self, name):
        self.page.screenshot(path=f"report/screenshots/{name}.png", full_page=True)