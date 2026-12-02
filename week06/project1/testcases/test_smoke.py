import pytest
import allure

from api.auth_api import AuthApi
from api.product_api import ProductApi
from utils.asserts import check_fields, check_json, check_status, check_value


@allure.feature("鉴权")
@allure.title("正确账号能登录，拿到 token")
@pytest.mark.smoke
def test_login_success(client):
    """1. 正向：正确账号能登录，拿到 token"""
    r = AuthApi(client).login("emilys", "emilyspass")
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["accessToken", "refreshToken", "username"])
    check_value(data, "username", "emilys")


@allure.feature("鉴权")
@allure.title("使用 token 能获取当前用户信息")
@pytest.mark.smoke
def test_me_with_token(client, auth_token):
    """2. 鉴权链：拿上一条的 token 查自己"""
    r = AuthApi(client).me(auth_token)
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["id", "username", "email"])
    check_value(data, "username", "emilys")


@allure.feature("商品")
@allure.title("查询不存在的商品要返回 404")
def test_product_not_found(client):
    """3. 反向：不存在的商品要 404 + 人话报错"""
    r = ProductApi(client).detail(99999)
    check_status(r, 404)
    data = check_json(r)
    check_fields(data, ["message"])