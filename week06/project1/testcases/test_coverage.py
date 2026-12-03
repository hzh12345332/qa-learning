import csv
import pathlib

DATA = pathlib.Path(__file__).parent.parent / "data" / "coverage.csv"
KINDS = ["正常", "边界", "非法", "缺参", "无权限"]


def test_all_kinds_covered():
    with open(DATA, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    kinds = {r["kind"] for r in rows}
    missing = [k for k in KINDS if k not in kinds]
    assert not missing, "[覆盖] 这几类一条用例都没有：%s" % missing