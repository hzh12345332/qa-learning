# Day 45 ｜ JMeter 收尾：断言 / CSV / 聚合报告

> 日期：2026-12-11（周五）｜ 任务 #24 第 2/2 天（JMeter 封版）
> 产出：`week07/day45/`（断言脚本 + CSV + HTML 报告）

## 一、加练：50 线程 × 20 循环 = 1000 请求

`summary = 1000 in 00:00:05 = 198.9/s Avg: 8 Min: 4 Max: 48 Err: 0`

- TPS 比昨天（51.7）涨 3.8 倍，但**线程涨了 5 倍** → 没跑满
- 原因：**ramp-up 5 秒 = 总时长 5 秒**，线程刚开满就结束
- Max 没变大（48 vs 50）→ 服务器还有余力，瓶颈在测试配置

## 二、200 不等于对

**添加断言后输出：**

```text
summary =   1000 in 00:00:05 =  197.9/s Avg:     8 Min:     5 Max:    41 Err:     0 (0.00%)
```

**把断言改错后输出：**

```text
summary =   1000 in 00:00:05 =  195.5/s Avg:     8 Min:     4 Max:    41 Err:  1000 (100.00%)
```

**UI界面结果树的响应断言：**

```text
Assertion error:false
Assertion failure:true
Assertion failure message:Test failed: text expected to contain /{"ok":false}/
```

- 可以在UI界面的failureMessage 里填Custom failure message（期望响应里有 ok:false）。这样报告里的报错就不是`Test failed: text expected to contain /.../`这种机械话了

## 三、三种失败怎么区分

| 现象 | responseCode | failureMessage | 断言执行了吗 |
| --- | --- | --- | --- |
| 服务器出错 | 500 | 空 | 执行了（但没断言 500） |
| 内容不对 | 200 | **有内容**（自定义消息） | ✅ 执行了并失败 |
| 连不上 | `Non HTTP response code: ...HttpHostConnectException` | 空 | ❌ 未执行 |

## 四、CSV 参数化

### 4.1 CSV 怎么配

- 加 CSV Data Set Config：右键线程组 → 添加 → 配置元件 → CSV 数据文件设置

| 字段 | 填什么 | 说明 |
| --- | --- | --- |
| 文件名 | urls.csv | 相对路径，相对于 .jmx 所在目录 |
| 文件编码 | UTF-8 | 中文路径必须设 |
| 变量名称 | path | 下面要用 ${path} |
| 分隔符 | , | 只有一列时随便 |
| 循环 | true | 文件读完了重新从头读（否则线程会停） |

### 4.2 三条生效证据

1. CSV 两行 → 各打 50 次
2. 状态码一半 200 一半 404
3. Err: 50 (50.00%)

**验证：**

- 运行脚本`jtl_stats.py`，得出`总请求 / URL 分布 / 状态码 / 每个 URL 的响应时间`
- 脚本运行命令：`python jtl_stats.py result-csv-20261211.jtl`是指定文件。`python jtl_stats.py`是默认读`result.jtl`

**验证result-csv-20261211.jtl输出：**

```text
URL 分布:     50  /api/ping      50  /api/nope
状态码:       50  200            50  404
成功/失败:    50 true / 50 false
每 URL 响应时间:
  /api/ping   50 次   平均 10.0ms   最大 39ms
  /api/nope   50 次   平均  7.9ms   最大 13ms
```

## 五、聚合报告

### 5.1 csv_test的聚合报告

| 项 | 值 |
| --- | --- |
| Label | HTTP请求 |
| #样本 | 100 |
| 平均值 | 9 |
| 中位数 | 9 |
| 90%百分位 | 11 |
| 95%百分位 | 16 |
| 99%百分位 | 22 |
| 最小值 | 5 |
| 最大值 | 23 |
| 异常 | 50.00% |
| 吞吐量 | 53.6/sec |
| 接收 | 13.09KB/sec |
| 发送 | 6.65KB/sec |

### 5.2 聚合报告和 summary 对比

| 列 | 含义 | 比 summary 多在哪 |
| --- | --- | --- |
| # Samples | 请求数 | 同 |
| Average | 平均响应 | 同 |
| Median | 中位数 | ✅ 50% 的请求比它快 |
| 90% Line | 90 分位 | ✅ 90% 的请求比它快 ← 最有用 |
| 95% Line / 99% Line | 更高分位 | ✅ 长尾 |
| Min / Max | 最快/最慢 | 同 |
| Error % | 错误率 | 同 |
| Throughput | TPS | 同 |

- 90% Line 为什么比 Average 有用：Average 会被少数慢请求拉高，也会被大量快请求拉低。90 分位告诉你"绝大多数用户的体验"。
- 例如：Average 10ms，但 90% Line 500ms —— 说明有 10% 的用户在等半秒。只看 Average 会漏掉这个

### 5.3 CLI 版：-e -o 生成 HTML 报告

| 参数 | 含义 |
| --- | --- |
| -e | 生成报告（generate report） |
| -o <目录> | 报告输出到哪（目录必须不存在或为空） |

**输入：**

```bash
"/c/Program Files/Java/jdk-17/bin/java" -jar "/d/apache-jmeter-5.6.3/bin/ApacheJMeter.jar" \
  -n -t csv_test.jmx -l c.jtl -e -o report_html
```

**终端输出：**

```text
summary =    100 in 00:00:02 =   50.8/s Avg:     9 Min:     6 Max:    44 Err:    50 (50.00%)
```

**生成文件：**

```text
report_html/
├── index.html            ← 直接双击打开，能发给别人
├── content/              ← 图表数据
├── sbadmin2-1.0.7/       ← 模板资源（3.2 MB）
└── statistics.json       ← ⭐ 机器可读的汇总
```

### 5.4 CLI 和 GUI 的区别

| 想知道 | CLI | GUI |
| --- | --- | --- |
| 断言失败的消息 | ✅ jtl 的 failureMessage | ✅ 结果树 |
| 断言失败时的响应内容 | ❌ | ✅ 结果树 |
| HTML 报告里有断言详情吗 | ❌ 没有（搜 assertion 无结果） | - |

### 5.5 statistics.json

**内容：**

```json
{
  "HTTP请求" : {
    "transaction" : "HTTP请求",
    "sampleCount" : 100,
    "errorCount" : 50,
    "errorPct" : 50.0,
    "meanResTime" : 9.379999999999999,
    "medianResTime" : 8.5,
    "minResTime" : 6.0,
    "maxResTime" : 44.0,
    "pct1ResTime" : 14.600000000000023,
    "pct2ResTime" : 18.94999999999999,
    "pct3ResTime" : 43.76999999999988,
    "throughput" : 54.88474204171241,
    "receivedKBytesPerSec" : 13.399595225027442,
    "sentKBytesPerSec" : 6.646199231613611
  },
  "Total" : {
    "transaction" : "Total",
    "sampleCount" : 100,
    "errorCount" : 50,
    "errorPct" : 50.0,
    "meanResTime" : 9.379999999999999,
    "medianResTime" : 8.5,
    "minResTime" : 6.0,
    "maxResTime" : 44.0,
    "pct1ResTime" : 14.600000000000023,
    "pct2ResTime" : 18.94999999999999,
    "pct3ResTime" : 43.76999999999988,
    "throughput" : 54.88474204171241,
    "receivedKBytesPerSec" : 13.399595225027442,
    "sentKBytesPerSec" : 6.646199231613611
  }
}
```

**作用：**

| 用途 | 说明 |
| --- | --- |
| 写性能报告 | 直接从 JSON 提取数字，不用手抄 |
| CI 判断阈值 | 比如 errorPct > 1% 就让流水线失败 |
| 对比两次压测 | 两个 JSON 一 diff，就知道有没有退化 |

### 5.6 两个坑：-o 目录和 -l 文件

**-o 目录：**

- 坑：-o 目录不干净
- 现象：`ERROR: Directory ...report_html is not empty`
- 解法：每次跑之前运行`rm -rf report_html`，或者换个名字

**-l 文件：**

- 坑：以为-l 指定的 jtl 文件是覆盖
- 现象：两次的数据混在一个文件里，但summary 只报「本次」，看到的数字和文件内容对不上
- 解法：每次跑之前 `rm -f xxx.jtl`，或者用带配置的名字（result-50x20.jtl）

## 六、今日 3 题

- Q095 | Err: 0.00% 能证明什么、不能证明什么？Assertion error: false 和 responseCode: 500 的区别是什么？ | Err: 0.00% 能证明状态码是 200，不能证明功能可用。Assertion error: false：服务器正常，但内容不对。responseCode: 500：服务器出问题了 | ✅ |
- Q096 | 怎么证明 CSV 真的生效了？（说出至少两条证据） | URL各打 50 次，状态码一半 200 一半 404，Err: 50 | ✅ |
- Q097 | 90% Line 和 Average 有什么区别？为什么报告里两个都要有？ | 90% Line 指的是有 90% 的请求比这个快，Average 指的是平均值。因为平均响应时间可以看出来程序是否符合预期，90% Line 可以看出来用户使用体验。 | 🔁 |

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-11（Day 45）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. §5.1 的「异常 50.00%」是断言失败还是 404？怎么区分？**

答：50% 是 404，不是断言失败。可以点 `index.html` 看错误类型，或看 jtl 的 `responseCode` 列。
判：✅ 对。补充：HTML 的 Errors 段按 responseCode 分组，所以 404 会显示、断言失败（responseCode 200）不一定显示。

**Q2. `-e -o` 的报告里能看到「哪个断言失败、失败消息是什么」吗？**

答：看不到，只能看整体。要看就用 GUI 的结果树，点具体请求。
判：✅ 对。**HTML 报告没有断言详情**（实测搜 `assertion` 无结果）；详情只在 jtl 的 `failureMessage` 和 GUI 结果树里。

**Q3. §5.1 的「Max 23」和 §5.3 的「Max 44」为什么不一致？**

答：23 是 CLI 的结果，44 是 GUI 的结果；GUI 要渲染界面，慢在渲染上。
判：⚠️ 半对。**GUI 渲染影响的是 TPS（压测机发得慢），不影响 Max**——Max 是服务器返回的时间。
23 和 44 的差别是**两次运行之间网络变了**。

**Q4. `c.jtl` 和 `result-csv-20261211.jtl` 有什么区别？**

答：没区别，只是跑 bash 时把 `-l result-csv-20261211.jtl` 打成了 `-l c.jtl`。
判：✅ 对。建议删掉 `c.jtl`，只留命名规范的 `result-csv-20261211.jtl`。

**Q5. 90% Line 11ms / Max 23ms / 100 请求，能推出什么？**

答：100 个请求的负载下，大多数（90%）用户响应在 11ms 左右，最慢约 23ms。
判：✅ 对。

**小结**：4 对 1 半对。Q3 暴露一个常见混淆——**压测机被拖慢（影响 TPS）≠ 服务器变慢（影响 Max）**。
