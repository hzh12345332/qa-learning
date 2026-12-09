import os
from datetime import datetime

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

# ===== 失败自动截图 =====

SHOT_DIR = "report/screenshots"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        page = item.funcargs.get("page")
        if page is None:
            return                      # 这条用例没有 page（比如纯逻辑测试）
        os.makedirs(SHOT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%H%M%S%f")[:9]
        path = os.path.join(SHOT_DIR, f"{item.name}_{stamp}.png")
        page.screenshot(path=path, full_page=True)
        rep.sections.append(("失败截图", path))      # ← 让路径出现在报告里