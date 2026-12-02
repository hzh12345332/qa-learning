import json
import pathlib

import pytest

from utils.api_client import ApiClient

import allure

HERE = pathlib.Path(__file__).parent       # 本文件所在目录 = week06/project1


def pytest_addoption(parser):
    """注册自定义命令行参数"""
    parser.addoption("--env", default="test", choices=["test", "prod"],
                     help="选哪份配置：test / prod")


@pytest.fixture(scope="session")
def cfg(request):
    """按 --env 读配置；路径从这个文件自己的位置拼，不靠 cwd"""
    env = request.config.getoption("--env")
    path = HERE / "config" / ("%s.json" % env)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    print("\n[cfg] %s -> %s" % (path.name, data))
    return data


@pytest.fixture
def trace(request):
    """每条用例一份请求记录，挂在 test item 上"""
    request.node._trace = []
    return request.node._trace


@pytest.fixture
def client(cfg, trace):
    """function 级：每条用例一个客户端，每个响应自动记进 trace"""
    c = ApiClient(cfg["baseUrl"], cfg["timeout"])

    def record(resp, *args, **kwargs):
        trace.append("%s %s -> %s" % (resp.request.method, resp.request.url, resp.status_code))

    c.session.hooks["response"].append(record)
    yield c
    c.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.failed:
        trace = getattr(item, "_trace", None)
        if trace is not None:
            snapshot = "\n".join(trace) or "（这次没发出请求）"
            rep.sections.append(("请求快照", snapshot))
            allure.attach(                        # ← 新增：同时挂进报告
                snapshot,
                name="请求快照",
                attachment_type=allure.attachment_type.TEXT,
            )