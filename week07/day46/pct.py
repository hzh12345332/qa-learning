"""从 jtl 算样本数 / TPS / 分位数。用法：python pct.py result/xx.jtl"""
import sys

path = sys.argv[1]
lines = open(path, encoding="utf-8").readlines()[1:]
rows = [l.split(",") for l in lines
        if l.strip() and len(l.split(",")) >= 4 and l.split(",")[0].isdigit()]

ts = [int(r[0]) for r in rows]
v = sorted(int(r[1]) for r in rows)
n = len(v)
span = (max(ts) - min(ts)) / 1000.0          # 实际跨度，不是写的 30 秒

def pct(p):
    return v[min(n - 1, int(n * p))]

print("%-26s n=%6d span=%5.1fs TPS=%6.0f avg=%6.1f p50=%5d p90=%5d p95=%5d p99=%6d max=%6d"
      % (path.split("/")[-1], n, span, n / span, sum(v) / n,
         pct(.50), pct(.90), pct(.95), pct(.99), v[-1]))