"""probe：把「用例代码」和「覆盖矩阵」对一次账。

只采集、不判定 —— 绝不自动生成断言。
"""
import csv
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent      # project1/
COVERAGE = ROOT / "data" / "coverage.csv"
# 这条不是接口用例，是"用例资产守门员"，不参与接口对账
EXCLUDE = "test_coverage.py"


def collect_cases():
    """问 pytest 要真实用例（文件 + 函数名，含 parametrize 展开）。

    别用 `--collect-only -q`：pytest 9 起它只打印「文件: 条数」，没有用例名。
    要用 `-v` 拿树形输出：
        <Module test_products.py>
          <Function test_product_detail[id=1]>
    """
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-v"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    ).stdout
    cases, module = [], None
    for line in out.splitlines():
        t = line.strip()
        if t.startswith("<Module ") and t.endswith(">"):
            module = t[len("<Module "):-1]
        elif t.startswith("<Function ") and t.endswith(">") and module:
            cases.append((module, t[len("<Function "):-1]))
    return cases


def load_coverage():
    with open(COVERAGE, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cases = collect_cases()
    api_cases = [c for c in cases if EXCLUDE not in c[0]]
    rows = load_coverage()

    print("| # | 文件 | 用例 |")
    print("|---|---|---|")
    for i, (mod, fn) in enumerate(api_cases, 1):
        print(f"| {i} | {mod} | `{fn}` |")

    print()
    print(f"pytest 收集到：{len(cases)} 条（含守门员 {len(cases) - len(api_cases)} 条）")
    print(f"接口用例：    {len(api_cases)} 条")
    print(f"覆盖矩阵：    {len(rows)} 行")
    if len(api_cases) == len(rows):
        print("对账：数量一致 ✅")
    else:
        print(f"对账：**不一致** ❌ 差 {len(api_cases) - len(rows)} 条（接口用例 - 矩阵行）")


if __name__ == "__main__":
    main()