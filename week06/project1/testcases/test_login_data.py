import csv
import pathlib

import pytest
import allure

from api.auth_api import AuthApi
from utils.asserts import check_fields, check_json, check_status, check_value


DATA = pathlib.Path(__file__).parent.parent / "data" / "login.csv"


def load_cases():
    with open(DATA, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

@allure.feature("鉴权")
@allure.title("登录失败 → 400，message 由数据驱动")
@pytest.mark.parametrize("case", load_cases(), ids=lambda c: c["case"])
def test_login_fails(client, case):
    """从 CSV 来的负向登录数据（密码错 / 用户不存在 / 缺密码）"""
    r = AuthApi(client).login(case["username"], case["password"])
    check_status(r, int(case["expect_status"]))
    data = check_json(r)
    check_fields(data, ["message"])
    check_value(data, "message", case["expect_msg"])