import allure

from api.auth_api import AuthApi
from utils.asserts import check_json, check_status, check_value


@allure.feature("鉴权")
@allure.title("不带 token → 401，提示缺 token")
def test_me_without_token(client):
    """没带 token → 401，而且告诉你缺的就是 token"""
    r = AuthApi(client).me()
    check_status(r, 401)
    check_value(check_json(r), "message", "Access Token is required")


@allure.feature("鉴权")
@allure.title("token 无效 → 401，提示无效")
def test_me_with_bad_token(client):
    """带了但无效 → 还是 401，但话不一样"""
    r = AuthApi(client).me("abc")
    check_status(r, 401)
    check_value(check_json(r), "message", "Invalid/Expired Token!")