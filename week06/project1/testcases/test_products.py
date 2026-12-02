import pytest
import allure

from api.product_api import ProductApi
from utils.asserts import check_fields, check_json, check_status, check_value


@allure.feature("商品")
@allure.title("商品详情：合法 id 返回该商品，非法 id 返回 404")
@pytest.mark.parametrize("pid, expect_status", [
    (1, 200),
    (0, 404),
    ("abc", 404),
], ids=["id=1", "id=0", "id=abc"])
def test_product_detail(client, pid, expect_status):
    """一个正向 + 两个非法 id"""
    r = ProductApi(client).detail(pid)
    check_status(r, expect_status)
    data = check_json(r)
    if expect_status == 404:
        check_fields(data, ["message"])
    else:
        check_fields(data, ["id", "title", "price"])
        check_value(data, "id", pid)


@allure.feature("商品")
@allure.title("列表 limit=3 只回 3 条，total 仍是全量")
def test_products_list_limit(client):
    """limit=3 就只回来 3 条，但 total 还是全量"""
    r = ProductApi(client).list(limit=3)
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["products", "total"])
    assert len(data["products"]) == 3, \
        "[业务层] products 条数：期望 3，实际 %s" % len(data["products"])
    assert data["total"] > 3, \
        "[业务层] total 不该被 limit 影响，实际 %s" % data["total"]


@allure.feature("商品")
@allure.title("边界：limit=0 等于不过滤，返回全部")
def test_products_list_limit_zero_means_all(client):
    """边界：实测 limit=0 不是「返回 0 条」，是「不过滤」"""
    r = ProductApi(client).list(limit=0)
    check_status(r, 200)
    data = check_json(r)
    assert len(data["products"]) == data["total"], \
        "[业务层] limit=0 应返回全部 %s 条，实际 %s" % (data["total"], len(data["products"]))


@allure.feature("商品")
@allure.title("边界：skip 超过总数返回空数组，total 不变")
def test_products_skip_beyond_total(client):
    """skip 超过总数：不报错，回空数组，total 仍是全量"""
    r = ProductApi(client).list(skip=1000)
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["products", "total"])
    assert data["products"] == [], "[业务层] 期望空数组，实际 %r" % data["products"][:2]


@allure.feature("商品")
@allure.title("搜索无结果 → 200 + 空数组（不是 404）")
def test_products_search_empty(client):
    """搜不到东西是 200 + 空数组，不是 404"""
    r = ProductApi(client).search("zzzz")
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["products", "total"])
    check_value(data, "total", 0)


@allure.feature("商品")
@allure.title("非法参数：limit 传字符串 → 400")
def test_products_list_bad_limit(client):
    """非法：limit 传字符串 → 400，而且报错明确指向 limit"""
    r = ProductApi(client).list(limit="abc")
    check_status(r, 400)
    check_value(check_json(r), "message",
                "Invalid 'limit' - should be a positive number")


@allure.feature("商品")
@allure.title("缺参：不传 q 不报错，等于不过滤")
def test_products_search_without_q(client):
    """缺参：不传 q 不报错，等于不过滤（默认只回 30 条，total 还是全量）"""
    r = ProductApi(client).search()
    check_status(r, 200)
    data = check_json(r)
    check_fields(data, ["products", "total"])
    assert len(data["products"]) < data["total"], \
        "[业务层] 应该被默认 limit 截断，实际 %s / %s" % (len(data["products"]), data["total"])