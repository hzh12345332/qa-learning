# Day 60 ｜ 项目 3 ⑥：指标量化 + 可视化

**把 Day59 落盘的 3 轮数据算成 7 个指标（3 轮均值 ± 样本标准差）+ 一份报告 + 4 张图 —— 端到端提效比 2.32× ± 0.21、漏测率 7.7%（2/26）、规则 vs 人工一致率 60.0%：README 第一屏能直接写结论。**

## 产物

| 位置 | 作用 |
|---|---|
| `ai-testcase-lab/src/metrics.py` | 只读 Day59 数据（human / ai-reviewed JSONL、三个 time JSONL、requirements.jsonl、calibration-cases.json、pilot）→ 7 大块：条数/拒收、规则 vs 人工 verdict、覆盖率、输出一致性、提效比、分歧分类、阈值 → 写 `metrics.json`（**唯一数字源**；不调 API、不重跑生成） |
| `ai-testcase-lab/reports/experiment/metrics.json` | 机读指标：counts / rule / human_review / agreement / disagreement / coverage / consistency / efficiency / threshold；每个含 3 轮值 + 均值 ± 样本标准差 |
| `ai-testcase-lab/src/report.py` | 读 metrics.json → 渲染 `reports/experiment-report.md`（§0–§9），**不做任何计算**（只排版） |
| `ai-testcase-lab/src/charts.py` | 读同一个 metrics.json → 用**标准库**拼 SVG 文本（本机没有 matplotlib）→ `reports/figures/` 4 张图 + `index.html` |
| `ai-testcase-lab/reports/experiment-report.md` | 实验报告 v1：§0 结论（README 第一屏可用的口径）/ §1 数据与口径 / §2 逐轮明细 / §3 覆盖率与漏测率 / §4 输出一致性 / §5 规则 vs 人工 60%（A/B）/ §6 阈值 0.85 不动 / §7 偏差与局限 / §8 图表 / §9 明天 README 可用句 |
| `ai-testcase-lab/reports/figures/` | `01-coverage.svg` / `02-efficiency.svg` / `03-agreement.svg` / `04-threshold.svg` + `index.html`（浏览器直接打开） |
| `week09/day60/01-指标量化与可视化笔记.md` | 214 行：六章 + Q140–Q142 + 今日问答 5 题 + 还没搞懂（已解 → 错题本） |
| `题库/QA-索引.md` | Q140–Q142 已同步（总 **142** 条；均 🔁） |
| `错题本/代码读写错题本.md` | 新开：C001–C003（`per=[]` vs `= {}` / list vs dict / `ms(d, nd)` 参数从哪来）；以后 Python / SQL / Shell 同类问题都记这里 |

## 实测结果

| 动作 | 结果 |
|---|---|
| `python src/metrics.py` | 7 指标全出：端到端提效比 **2.32× ± 0.21**（2.24 / 2.16 / 2.56）；纯生成 197.8× ± 71.4（仅参考）；漏测率 **7.7%（2/26）**（反向 1/25 = 4.0%）；规则有效率 **82.2% ± 3.8pp**（80.0 / 80.0 / 86.7）；人工可采纳率 100%（45/45）；规则 vs 人工一致率 **60.0% ± 11.5pp**（66.7 / 66.7 / 46.7，27/45）；覆盖率 **AI 80.2% ± 7.7pp / 人工 59.3% ± 3.7pp**；输出一致性 **AI 0.832 vs 人工 0.498**；拒收 0/45 |
| 漏测的两个场景 | 都在 REQ-B-001：**主播取消直播、通知被关闭**；反向（人工漏、AI 有）= 1/25：C-001「跨项目越权」 |
| 分歧 18 条 | A 类 8（规则弃用 vs 人工可直接，全 C-001，executable=0，**6×5/0/5 + 2×4/0/5**，`ACTION_RE` 漏「导出 / 生成 / 检查 / 查询 / 读取 / 执行」）+ B 类 10（7 条 validity=4 补了未验证细节 → 4.6 ≥3.5 可直接采用；3 条 validity=5 步骤不具体 / 预期少断言） |
| 阈值 | 0.85 三方法 **TP0 FP0 FN2 TN8**；最佳 2-gram 0.40（0.35、0.40）/ 3-gram 0.30（0.20、0.25、0.30）/ 字集合 0.60；pilot 40 对影响预览 2→11 / 1→11 / 3→13（无标签）；B-001↔B-002 分数倒挂 → 特征问题；`SIM_THRESHOLD` 保持 0.85 不动 |
| `python src/report.py` | → `reports/experiment-report.md`（10 节 §0–§9）；数字全部来自 metrics.json |
| `python src/charts.py` | → 4 个 SVG + `index.html`；4 张图实测在 Edge 里正常显示（没 matplotlib） |
| 提交 | `ai-testcase-lab` 待提交（metrics / report / charts + metrics.json + experiment-report.md + figures/）；`qa-learning` 待提交（day60 笔记 + README + PLAN + 题库 + 错题本 + AGENTS） |

## 怎么跑

```bash
cd /d/work/ai-testcase-lab
python src/metrics.py    # → reports/experiment/metrics.json（只读 Day59 数据，不调 API）
python src/report.py     # → reports/experiment-report.md
python src/charts.py     # → reports/figures/01..04.svg + index.html
# 打开 reports/figures/index.html（浏览器，离线可看）
```

> 只读 Day59 的 3 轮数据，**不重跑 `experiment.py`**；改口径只改 `metrics.py`（数字单一来源），report / charts 跟着变。Windows 重定向含 `↔` 时加 `PYTHONIOENCODING=utf-8`。

## 今天踩的坑 / 注意

- **数字只有一个来源**：`metrics.json` 由 `metrics.py` 算；`report.py` / `charts.py` 只是读它排版 / 画图——不然两处会打架。
- **覆盖率是「每轮平均」，漏测率是「3 轮并集」**：分母 27 vs 26；所以 80.2% 与 7.7%（2/26）不矛盾。漏测率不是「被采用的用例」算——弃用 / 查重命中计入覆盖（C-001 R1 9/9 靠 3 条弃用，去掉只剩 5/9）。
- **`gen_seconds` 是秒**：÷60 再和复核分钟相加；纯生成 197.8× 别当主指标——复核占端到端 **97.9%–99.2%**。
- **报均值 ± 样本标准差（n−1）**，不报最高：A-001 三轮 55.6 / 100 / 55.6 → 70.4 ± 25.7pp；`stdev`(n−1) vs `pstdev`(÷n) 的区别**跟「和谁比」无关**（是把 3 轮当样本还是总体）。
- **一致率 60% 不是「规则准确率」**：A 类 8（词表误伤）+ B 类 10（判据尺度 / 看不出）；今天不改 rules（协议冻结；改则 45 条 + 12/28 基线全量重算）。
- **A 类不是全 5/0/5**：6×5/0/5 + 2×4/0/5；`ACTION_RE` 漏的词是「导出 / 生成 / 检查 / 查询 / 读取 / 执行」。
- **本机没 matplotlib**（实测 `ModuleNotFoundError`）→ 用标准库拼 SVG；误差棒 ±sd、柱顶标签、0.85 虚线、最佳点圈点都是手画的（`rect`/`line`/`text`）。
- **「还没搞懂」的问题别只留一句**：已解的三条（list vs dict / `ms(d, nd)`）记进 `错题本/代码读写错题本.md`（C001–C003）。

## 判据验收（#34 第 2/2 天）

| 判据 | 结果 |
|---|---|
| B1 7 指标 + 3 轮均值 ± 样本标准差 | ✅ `metrics.json` 全；与手册参考一致（2.32 ± 0.21 / 7.7% (2/26) / 82.2 ± 3.8pp / 60.0% / 80.2 ± 7.7pp / 59.3 ± 3.7pp / 0.832 vs 0.498） |
| B2 `src/metrics.py` 只读数据、不调 API | ✅ 没有 urllib / requests / deepseek；输入全是 Day59 落盘 JSONL；复跑与手册参考数值一致 |
| B3 `src/report.py` → `experiment-report.md` §0–§9 | ✅ 10 节；从 metrics.json 渲染，数字不手抄 |
| B4 `src/charts.py` → `reports/figures/` 4 SVG + index.html | ✅ 浏览器能打开（Edge 实测中文正常）；无 `_try-*` 残留 |
| 没改 `rules.py` / `scoring.md` / `prompt` / `SIM_THRESHOLD` / `experiment.md`；没重跑 `experiment.py`；pilot 未混入 | ✅ `git status` 只有新增文件；`reports/experiment/` 的 12/28 数据文件 mtime 未变 |
| 笔记六章 + Q140–Q142 + 还没搞懂（已解）；sync + 体检 | ✅ 214 行；体检 10 项 OK；题库 Q140–Q142（总 142） |
| 今日问答 5 题 | **1 ✅ 3 ⚠️ 1 ❌**（Q4 对；Q1 / Q2 / Q5 半对；Q3 错：n−1 vs n 与「和谁比」无关） |
| 两仓库 commit / push | ⏳ 待提交（见上） |

## 加练（12/30 周三早上做）

**给明天 README 第一屏写 3 句话草稿**（≤120 字，每句标 JSON 键路径）→ `week09/day60/02-README第一屏草稿.md`：

- [x] 4 个数字与 `metrics.json` 完全一致；能指出 JSON 键 —— 12/30 实测：`efficiency.e2e` / `coverage.leakage` / `rule.efficiency` / `agreement.overall` 全对（草稿 `week09/day60/02-README第一屏草稿.md`）
- [x] 不把纯生成 197.8× 当主指标；不把 7.7% 写成「AI 漏一半」；不把 60% 写成「准确率」—— 草稿都对（主指标端到端；「相对人工 3 轮并集」；一致率）
- [x] 30 秒能口述「为什么 2.32× 比 197.8× 低」（复核占 AI 端到端 97.9%–99.2%）—— 草稿末尾已写
- [x] 写成 / 没写成，卡在哪 —— ✅ 写成；卡在「JSON 键路径」术语 + 漏了 30 秒口述行（已补）

> 题目与提示代码见 Day60 手册 §12；`reports/experiment/metrics.json` 已落盘。

## 明天（12/30 周三 Day 61 · #35）

**项目 3 收尾 + README + 简历素材** —— 一条命令跑通（读数据集 → 生成 / 解析 → 打分 → 指标表 / 报告）；README 第一屏写「端到端 2.32× ± 0.21、漏测率 7.7%（2/26）」并把 4 张图 / 链接放进去；「已知问题 / 下一步」（v2 候选、0.85 保持、扩标注 / 三元组）写进 README；简历 3–4 行素材（1 句项目描述 + 3 个数字 + 1 个取舍）。12/31 简历定稿；1/1–1/2 八股 A/B/C；1/3 休息 + M4 验收（项目 3 能演示 + 简历终稿）；1/4 起投递。
