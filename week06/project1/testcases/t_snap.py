from api.auth_api import AuthApi
from utils.asserts import check_fields, check_json, check_status

import allure

@allure.title("要一个不存在的字段")
def test_snap_demo(client):
    """故意挂：要一个不存在的字段"""
    r = AuthApi(client).login("emilys", "emilyspass")
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["accessToken", "不存在的字段"])