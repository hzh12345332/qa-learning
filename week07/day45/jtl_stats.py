"""统计 JMeter jtl：URL 分布 / 状态码 / 成功失败 / 每个 URL 的响应时间

用法：
    python jtl_stats.py result-csv-20261211.jtl
    python jtl_stats.py                    # 默认读 result.jtl
"""
import csv
import statistics
import sys
from collections import Counter, defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else "result.jtl"
rows = list(csv.DictReader(open(path, encoding="utf-8")))

print(f"文件   : {path}")
print(f"总请求 : {len(rows)}")

print("\nURL 分布:")
for url, n in Counter(r["URL"] for r in rows).most_common():
    print(f"  {n:6d}  {url}")

print("\n状态码分布:")
for code, n in Counter(r["responseCode"] for r in rows).most_common():
    print(f"  {n:6d}  {code}")

print("\n成功 / 失败:", dict(Counter(r["success"] for r in rows)))

by_url = defaultdict(list)
for r in rows:
    by_url[r["URL"]].append(int(r["elapsed"]))

print(f"\n每个 URL 的响应时间（ms）:")
print(f"  {'URL':46s} {'次数':>5s} {'平均':>7s} {'最大':>7s}")
for url, xs in by_url.items():
    print(f"  {url:46s} {len(xs):5d} {statistics.mean(xs):7.1f} {max(xs):7d}")
