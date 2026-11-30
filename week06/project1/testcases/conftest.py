import pytest

from api.auth_api import AuthApi
from utils.api_client import ApiClient


@pytest.fixture(scope="session")
def auth_token(cfg):
    """整个会话只登录一次，把 token 给后面所有用例用"""
    c = ApiClient(cfg["baseUrl"], cfg["timeout"])
    r = AuthApi(c).login("emilys", "emilyspass")
    assert r.status_code == 200, "[前置] 登录失败：%s" % r.status_code
    token = r.json()["accessToken"]
    c.close()
    return token