# Day 39 ｜ 等待策略：为什么不需要 sleep（半天）

产出：

| 文件 | 内容 |
|---|---|
| `week06/day39/01-等待策略与trace笔记.md` | 七章：三层等待 / 硬等 vs 断言重试（实测） / trace / 超时定性 / 自检 10 题 / 3 题 |
| `practice/01_sleep_vs_expect.py` | 三组实验：不等 / 硬等 N 毫秒 / `expect`，每一步**都带耗时** |
| `practice/02_trace.py` | 故意让 `to_have_count(99)` 失败 → `trace.zip` + 全页截图 |
| `practice/trace-before.png` | trace 里失败那一步的 Before 快照（6 个商品卡片都在） |
| `.gitignore` | 补 `week*/**/trace*.zip` —— 原本**没有** zip 规则，628 KB 的 trace 会被提交 |

**跑一遍**：

```bash
cd /d/work/qa-learning/week06/day39/practice

python 01_sleep_vs_expect.py      # 三组实验（数字每次都不同，这正是要你看的）
python 02_trace.py                # 造一次失败 → trace.zip
python -m playwright show-trace trace.zip    # 打不开就拖进 trace.playwright.dev
```

## 今天搞清的八点

1. **等待有三层**：L1 自动等待（动作前，30 s）→ L2 断言重试（`expect`，**5 s**）→ L3 显式等待（`wait_for_*`，等事件）。
   `wait_for_timeout` **不在三层里** —— 它等的不是条件，是钟表。
2. **自动等待查五样**：Visible / **Stable** / Receives Events / Enabled / Editable。
   **Stable 最值钱**：等元素连续两帧不再移动才点 —— 这就是 Selenium 时代"点偏/点不到"的根因。
3. **两个超时旋钮，默认值不同**：`action timeout` **30 s**（click/fill）、`expect timeout` **5 s**（断言）。
   今天就是被这个 5 秒绊倒的：`expect` 报 `with timeout 5000ms`，而页面实际要 5.1 s。
4. **`performance_glitch_user` 的"慢"是 CPU 忙等**（源码 `for(; now < t+5000;);`），**阻塞页面主线程**，不是网络慢。
   所以它会连累**所有**发往页面的求值 —— 包括 `.count()`。
5. **硬等的真实耗时 = max(你睡的时间, 页面忙的时间)**。
   实测「睡 3000ms 却耗时 5.0s」—— 你设的数字只是**下限**，决定不了上限。
6. **两种「0 个」是两种失败**：`0.0s 拿到 0` = 问得太早（还没渲染）；`5.0s 拿到 0` = 被忙等堵住，醒来还是旧 DOM。
   **光看商品数分不清，必须同时记耗时。**
7. **超时不能定案**，它只说明"窗口内没满足条件"。四类：① 真缺陷 / ② 假失败 / ③ flaky / ④ 用例写错。
   **第一步永远是放大 timeout 再跑一次**；第二步进 trace 看元素在不在；第三步才重跑 3–5 次定性。
8. **截图答"当时长什么样"，trace 答"为什么会变成这样"**。
   trace 的 `Log` 面板会直接写 `locator resolved to 6 elements` —— **"当时有几个"不用数截图**。

## 备注（今天的坑）

- **`expect` 默认只等 5 秒**，不是"一直等"。慢页面要单条给 `timeout=30_000`，**不要**去改 `page.set_default_timeout`（那管的是动作）。
- **只记"拿到了什么"不记"花了多久"会被骗**：忙等把 `.count()` 堵了 4 秒，看起来像"等 1 秒就够"，其实是排队。
- **同一份代码跑出三种结果**：`(6, 1.0s)` / `(0, 5.0s)` / `(6, 5.0s)` —— 这就是 flaky 的诞生现场。
- **trace 里 Network 的红点大半是噪音**：`events.backtrace.io` 的 401（token 是占位符 `UNIVERSE/TOKEN`）。
  **判据：先看域名是不是被测系统**。
- **`trace.zip` 原本没被 `.gitignore` 挡**（628 KB、每次跑都变）→ 已补 `week*/**/trace*.zip`。

## 判据验收（重排表 #22 第 2/2 天）

| 判据 | 状态 |
|---|---|
| 说出三层等待 + 自动等待五项检查 | ✅ |
| `expect` vs `wait_for_timeout` 的本质区别（一句话） | ✅ 等条件 vs 等钟表 |
| 硬等的三组实测（含耗时）已记录 | ✅ |
| `02_trace.py` → `trace.zip` + 全页截图 | ✅ |
| **能打开 trace 并指出**：失败动作 / 前一个成功动作 / 当时 6 个卡片 | ✅ |
| 能一句话说清截图 vs trace 的分工 | ✅ |
| 超时的四类 + 定性顺序 | ✅ 新增 §四 |
| 笔记七章 + 自检 10 题 + 今日 3 题 | ✅ 10/10 |
| 题库 +3（Q080–Q082） | ✅ `sync_qa` 解析 78 题 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/04 | 定位 | 从今天的 `trace.zip` 里读出「失败前发生了什么」三问 | ⬜ **12/05 早上 15 分钟做** | |
| 12/03 | 定位 | 6 元素 × 2 候选定位器 + 一句话理由 | ✅ | `get_by_test_id` 忘了 `set_test_id_attribute("data-test")` → 永远 0，和「空车不渲染」叠成同一个 0 |

> **规则（12/03 定版）**：加练在**次日开工前**做，不占收工时间；周一生不出题 → 用独立轮换题兜底。

## 明天（12/05 周六）：缓冲 / 补漏日（6 h）

**不学新东西，只结清三笔账：**

| # | 事 | 判据 |
|---|---|---|
| 1 | **M2 真·新机器自跑**（联网 `pip install`，不用 `--no-index`） | 三条命令跑出 18 passed + 报告 |
| 2 | **`flaky_detect` 量化项目 1 的稳定性**（5 轮） | 判定 stable / flaky，写进项目 README「已知限制」 |
| 3 | **`tools/probe.py` 预期采集器**（可砍） | 从 `cases.json` 出 markdown 表格 |

**做不完就砍第 3 件**，前两件是硬账。周日（12/06）休息 + 第六周复盘（AGENTS 瘦身也在这天）。
