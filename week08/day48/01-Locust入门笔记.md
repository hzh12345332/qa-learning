# Day 48 ｜ Locust 入门 + 报告打磨

> 日期：2026-12-15（周二）｜ 任务 #26 第 1/1 天
> 产出：`week08/day48/locustfile.py` + 三档 CSV

## 一、今天改掉了什么

- 将 `JMeter` 改成 `Locust`。产物由 `.jtl` 改为 `.csv`

## 二、Locust 脚本

### 2.1 最小 locustfile.py

```py
from locust import HttpUser, task, constant


class PingUser(HttpUser):
    host = "http://47.119.188.156"
    wait_time = constant(0)          # 无思考时间：和 JMeter 的 no think time 一致

    @task
    def ping(self):
        self.client.get("/api/ping")
```

| 代码 | 含义 |
| --- | --- |
| host | 被测地址（注意不带 /api/ping） |
| wait_time = constant(0) | 每个虚拟用户不等待，立刻发下一个请求 |
| @task | 一个虚拟用户要做的事 |

- wait_time 不设会默认每请求之间随机等 1–2 秒 —— 那 TPS 会被「思考时间」卡住， 和昨天的 JMeter 就不是同一个条件了。必须设 constant(0) 才可比。

### 2.2 运行 locustfile.py的命令

```bash
locust -f locustfile.py --headless -u 10 -r 5 -t 30s --csv result
```

| 参数 | 含义 | 对应 JMeter |
| --- | --- | --- |
| -u 10 | 虚拟用户数 | -Jthreads=10 |
| -r 5 | 每秒启动几个用户 | -Jramp=5 |
| -t 30s | 跑多久 | -Jduration=30 |
| --headless | 不开 Web UI，命令行直接跑 | -n |
| --csv result | 生成 result_stats.csv 等 | -l x.jtl |

## 三、三档对照：换工具瓶颈不变

### 3.1 跑三档

**输入：**

```bash
for u in 10 50 100; do
  locust -f locustfile.py --headless -u $u -r 5 -t 30s --csv "locust-$u"
done
```

- 输出：`locust-10_stats.csv`

### 3.2 `.csv`和`.jtl`的结构对比

| 列 | 对应昨天的指标 |
| --- | --- |
| Request Count | 请求数 |
| Requests/s | TPS |
| Median Response Time | p50 |
| Average Response Time | Avg |
| 95% / 99% | p95 / p99 |

### 3.3 对照表

| 线程 | JMeter TPS（昨天的） | Locust RPS（今天） | 差多少 |
| --- | --- | --- | --- |
| 10 | 1199 | 1089.7 | -9.1% |
| 50 | 1880 | 1713.9 | -8.8% |
| 100 | 1887 | 1738.1 | -7.9% |

- 结论：瓶颈还是 3 Mbps（两个都远低于服务器 87,872）， 换成 Locust，拐点还是 50、TPS 低 8–9%——这是客户端实现的差别（gevent 协程 vs Java 线程），不是瓶颈变了。

### 3.4 一个要注意的差异

**Median 涨了：**

| 用户 | JMeter p50 | Locust Median |
| --- | --- | --- |
| 10 | 8 | 9 |
| 50 | 8 | 22 |
| 100 | 8 | 28 |

**结论：**

- 两个工具的「响应时间」都包含客户端开销（JMeter 的线程调度也算）
- 差别在量：Locust 的 gevent 协程调度在用户多时开销更明显 —— 所以 Median 涨得快
- （这个解释目前是推测）

**线程 vs 协程（推测的根源）：**

| | 线程（JMeter） | 协程（Locust / gevent） |
|---|---|---|
| 谁调度 | OS 内核 | 用户态 event loop |
| 切换成本 | 高（微秒级、进内核） | 低（函数调用级） |
| 内存 | 每线程 1–8 MB | 每协程几 KB |
| 并发量 | 几千 | 几万 |
| CPU 用几核 | **多核** | **单进程 = 1 个 Python 线程 = 1 核** |

> **推测**：Locust 的 100 个协程挤在 1 个核上 → 每个协程等 CPU 的时间变长 → Median 涨、RPS 低 9%。
> **怎么验证**：跑 100 用户时看 Locust 进程的 CPU —— 若「单核 100%、总 CPU 只有 1/N」就坐实。

### 3.5 如果 `JMeter`和`Locust`差距过大，如何排查

| 差得远 | 查什么 |
| --- | --- |
| 明显偏低 | wait_time 是不是没设 constant(0)？默认 1–2 秒会砍掉 90% |
| 明显偏高 | 请求真的发出去了吗？看 Request Count 对不对 |
| 时高时低 | 公网波动（昨天 Max 14 秒那次也是公网），多跑几次 |

## 四、两种工具对比

### 4.1 对比表

| 角度 | JMeter | Locust |
| --- | --- | --- |
| 脚本语言 | XML（GUI 生成） | Python |
| 并发模型 | 线程 | 协程（gevent） |
| 安装 | 解压 + JDK | pip install |
| 界面 | GUI + CLI | Web UI + --headless |
| 结果 | jtl / HTML | CSV / HTML |
| 加断言 | 响应断言组件 | 直接写 assert |
| 加逻辑 | 函数助手 / 插件 | 直接写 Python |
| 适合 | 复杂协议（FTP/JDBC）、非开发人员 | 开发 / SDET、需要复杂逻辑 |

### 4.2 什么时候用哪个

| 场景 | 选谁 |
| --- | --- |
| 协议多、要拖拽 | JMeter |
| 压测里要读 CSV / 算 token / 处理登录 | Locust（Python 写好办） |
| 公司已经用 JMeter 做 CI | JMeter |
| 团队会 Python、脚本要进代码库 | Locust |

## 五、今日 3 题

- Q104 | Locust 的 wait_time 不设会怎样？为什么要设成 constant(0)？ | 不设置会有默认有1-2秒等待时间，会导致TPS偏离较多。因为设成 constant(0) 可以让每个虚拟用户不等待，立刻发下一个请求。 | ✅ |
- Q105 | JMeter 的 p50 在 Locust 的 CSV 里叫什么？Requests/s 对应什么？ | 叫`Median Response Time`，Requests/s 对应`TPS` | ✅ |
- Q106 | 换成 Locust 之后，为什么 TPS 还是 1880 左右？ | 因为换工具不会改变环境属性。瓶颈是环境的属性，不是工具的属性 | ✅ |

## 六、断言：failures.csv 和 exceptions.csv 的区别

| 文件 | 装什么 | 什么时候有 |
|---|---|---|
| failures.csv | HTTP 层失败（4xx/5xx、连接错误） | `r.failure()` 或默认 raise_for_status |
| exceptions.csv | Python 异常（assert、代码 bug） | 没被 catch_response 捕获的异常 |

- 默认（不用 with）：4xx/5xx 自动算失败
- 内容断言：`with self.client.get(..., catch_response=True) as r:` + `r.failure()`
- **裸 assert → exceptions.csv，Failure Count 仍是 0**
- **`catch_response=True` + 裸 assert → `Request Count` 变成 0**（实测 232 次 assert，stats 里一条都没记）—— 比进 exceptions 更糟
- **默认只查 4xx/5xx，不是「等于 200」** —— 201/204/301/302 默认也算成功；要严格 200 要自己写 `if r.status_code != 200: r.failure(...)`

> 还没搞懂：Locust 的 Median 为什么涨得比 JMeter 快，还没验证

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-15（Day 48）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. `failures.csv` 和 `exceptions.csv` 分别装什么？为什么裸 `assert` 失败后 `Failure Count` 还是 0？**

答：failures 装 HTTP 层的失败，exceptions 装 Python 层的异常。裸 assert 会被归到 Python 层异常。Locust 默认只检查状态码，内容断言必须 `catch_response=True` + `r.failure()`。

判：✅ **对**。这也是 Locust 和 JMeter 最不一样的地方：**JMeter 的断言是组件，Locust 的断言要自己接进 `r.failure()`**，否则统计口径会错。

**Q2. `stats.csv` 里 `GET,/api/ping` 和 `,Aggregated` 两行，什么时候数字会不一样？**

答：现在只有一个路径和一个主机名，所以一样。当路径、主机名有多个时，数字就会不同。

判：✅ **对**。`Aggregated` 是所有 endpoint 的合计。

**Q3. Locust 的 `Median` 从 9 涨到 22/28，但 JMeter 的 `p50` 一直 8ms —— 为什么？**

答：工具不同导致的偏差。一个测的是网络+服务器，一个把客户端开销也算进去了。

判：⚠️ 半对。**两个工具的响应时间都包含客户端开销**（JMeter 的线程调度也算），
不是「一个测一个不测」。**差别在量**：Locust 的 gevent 协程调度在用户多时开销更明显，所以 Median 涨得快。
（这个解释目前是**推测**，还没验证。）

**Q4. Locust 比 JMeter 低 8–9%，是瓶颈变了吗？**

答：不是瓶颈变了，差在客户端的反应速度，Locust 把客户端的反应速度也算进吞吐量里了。

判：⚠️ 半对。**不是瓶颈变了 —— 对**。但「算进吞吐量里」这个说法不对：
两个工具测到的都是**客户端视角的 RPS**，不存在谁「算进去」。实际是 **Locust 的客户端开销更大 → 同样的环境发得少一点**
（gevent 协程 + geventhttpclient vs Java 线程 + Apache HttpClient）。

**Q5. 目标从 1738 提到 3000，先改什么？怎么知道改对了？**

答：先升出网带宽；改完再压，先看拐点、再看 TPS、最后看 p99。拐点后移 + TPS 明显提升 + p99 没超预期，就证明改对了。

判：✅ **基本对**。三点顺序也好：**拐点 → TPS → p99**（先看趋势、再看容量、最后看体验）。
补一个：「p99 没超预期」的「预期」要写成**具体 SLA 阈值**，不能是「感觉还行」。

