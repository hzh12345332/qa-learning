"""按秒统计 jtl 的请求数，打印 ASCII 柱状图。用法：python sec_tps.py xx.jtl"""
import sys
from collections import Counter

path = sys.argv[1]
rows = [l.split(",") for l in open(path, encoding="utf-8").readlines()[1:] if l.strip()]

# ① 残行过滤：正常数据行至少有 4 个字段（timeStamp,elapsed,label,responseCode）
rows = [r for r in rows if len(r) >= 4 and r[0].strip().isdigit()]
if not rows:
    sys.exit("没有可用的样本")

# ② 中位数兜底：偏离中位数 1 小时以上的，一定是残行
ts = sorted(int(r[0]) for r in rows)
med = ts[len(ts) // 2]
rows = [r for r in rows if abs(int(r[0]) - med) < 3_600_000]

t0 = min(int(r[0]) for r in rows)
bucket = Counter((int(r[0]) - t0) // 1000 for r in rows)
peak = max(bucket.values())

print(f"{path}\n  样本 {len(rows)}  峰值 {peak}/s  跨度 {max(bucket) + 1}s\n")
for s in range(max(bucket) + 1):
    n = bucket.get(s, 0)
    print(f"{s:2d}s {n:5d} " + "#" * round(n / peak * 50))

# 接在 sec_tps.py 末尾
first, last = 5, max(bucket) - 1          # 掐掉前 5 秒和最后 1 秒
steady = [bucket.get(s, 0) for s in range(first, last + 1)]
if steady:
    print(f"\n稳态（{first}–{last}s）平均 {sum(steady)/len(steady):.0f}/s  最低 {min(steady)}  最高 {max(steady)}")