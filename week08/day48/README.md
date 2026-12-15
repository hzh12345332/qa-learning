# Day 48 ｜ Locust 入门 + 报告打磨

**今天的结论一句话：换了工具（JMeter → Locust），拐点还是 50，瓶颈还是 3 Mbps —— 瓶颈是环境的属性，不是工具的属性。**

## 产物

| 文件 | 作用 |
|---|---|
| `locustfile.py` | 最小 Locust 脚本（`host` / `wait_time=constant(0)` / `@task`） |
| `locust-10_stats.csv` 等 | 三档 CSV（**被 `.gitignore` 挡**，中间产物） |
| `01-Locust入门笔记.md` | 191 行：脚本 + 三档对照 + 工具对比 + 断言节 + 问答 |

## 核心结论

| 用户 | JMeter TPS（昨天） | **Locust RPS（今天）** | 差 |
|---|---|---|---|
| 10 | 1199 | **1089.7** | −9.1% |
| 50 | 1880 | **1713.9** | −8.8% |
| 100 | 1887 | **1738.1** | −7.9% |

- **拐点还是 50**（50 → 100 只涨 1.4%）
- **瓶颈还是 3 Mbps 带宽**（1738 远低于服务器 87,872）
- **Locust 比 JMeter 低 8–9%** —— 客户端实现的差别（gevent 协程 vs Java 线程），不是瓶颈变了

## 怎么跑

```bash
cd /d/work/qa-learning/week08/day48

# 三档
for u in 10 50 100; do
  locust -f locustfile.py --headless -u $u -r 5 -t 30s --csv "locust-$u"
done

# 看结果
cat locust-50_stats.csv | cut -d, -f1,2,3,4,5,9,10
```

> 必须在 `day48` 目录里跑 —— `-f` 和 `--csv` 都是**相对路径**，从根目录跑会找不到 `locustfile.py`，CSV 也会生成在根目录。

## 今天踩的坑

- **`wait_time` 不设** → 默认随机 1–2 秒思考时间，TPS 会被砍掉 90%，和 JMeter 条件不对齐
- **裸 `assert` → `exceptions.csv`**，`Failure Count` 还是 0
- **更糟的**：`catch_response=True` + 裸 assert → **`Request Count` 变成 0**（请求完全不被统计）—— 实测 232 次 assert，stats 里一条都没记
- **正确断言**：`catch_response=True` + `try/except` + `r.failure(str(e))`
- **默认只查「4xx/5xx 算失败」**，不是「等于 200」—— 201/204/301/302 默认也算成功
- **CSV 被 `.gitignore` 挡**（`*.csv`），不进仓库

## 判据验收（重排表 #26）

| 判据 | 结果 |
|---|---|
| `locust --version` 通 | ✅ 2.48.0 |
| `locustfile.py` 三处核心齐全 | ✅ |
| 三档 CSV 各一份 | ✅ |
| 对照表填完，能说清「瓶颈还是带宽」 | ✅ |
| 报告打磨三项完成 | ✅ |
| 笔记四章 + 今日 3 题 | ✅ |

## 加练（12/16 早上做）

**题目**：给 `locustfile.py` 加**断言** —— 状态码 200 + 响应体 `{"ok":true}`。

**判据**：

- [ ] 用 `with self.client.get("/api/ping", catch_response=True) as r:` + `r.failure(...)`
- [ ] 故意把断言写错 → `Failure Count` 变成非 0
- [ ] 能说出「裸 assert → exceptions.csv，Failure Count 还是 0」

## 明天（12/16 周三，Day 49）

**Docker 基础**（#27）—— 镜像 / 容器 / 数据卷，把项目 2 或服务塞进容器。
