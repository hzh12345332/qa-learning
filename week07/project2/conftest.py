import pytest
from playwright.sync_api import sync_playwright, expect

from config import settings

# 全局只设一次：默认 5s 对公网不够
expect.set_options(timeout=settings.TIMEOUT_MS)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture()
def page(browser):
    ctx = browser.new_context()
    page = ctx.new_page()
    yield page
    ctx.close()