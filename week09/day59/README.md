# Day 59 ｜ 项目 3 ⑤：实验设计 + 基线对照

**把「AI 快多少、漏多少」落成一场预注册、可复现、能对简历负责的实验 —— 3 需求 × 5 条 × 3 轮（人工 / AI）+ 45 条盲评 + 阈值实验，0.85 先不动。**

## 产物

| 位置 | 作用 |
|---|---|
| `ai-testcase-lab/docs/experiment.md` | 实验设计 v1（预注册）：4 个问题 / 样本（主 3 条 A-001 / B-001 / C-001 各 9 个场景，A-002 扩展）/ 分组 H vs E / N=5、3 轮 / 字段 / 指标公式 / 阈值实验 / 偏差与局限（含「已看过缺口表」） |
| `ai-testcase-lab/src/experiment.py` | 四个子命令：`baseline`（human-r*.txt → 校验 → 同一套规则 v0 打分 → human-r*.jsonl + human-time.jsonl）、`ai`（3 轮生成 → ai-r*.jsonl + ai-time.jsonl；已存在默认跳过、`--force` 重跑；拒收写 ai-rejects.jsonl）、`sheet`（盲评材料 review-r*.md/.txt，**不含规则分**）、`review`（校验 + 合并 → ai-r*-reviewed.jsonl + review-time.jsonl + 一致率） |
| `ai-testcase-lab/src/threshold_lab.py` | 3 方法（2-gram / 3-gram / 字集合 Jaccard）× 17 阈值（0.10–0.90）× 10 标注对 → TP/FP/FN/TN、最佳阈值（含并列区间）、pilot 40 对影响预览 → `reports/similarity-threshold.md` |
| `ai-testcase-lab/reports/experiment/` | 人工基线 `human-r{1,2,3}.txt/.jsonl` + `human-time.jsonl`（9 行）；AI `ai-r{1,2,3}.jsonl` + `ai-time.jsonl`（9 行）；盲评 `review-r{1,2,3}.md/.txt` + `ai-r{1,2,3}-reviewed.jsonl` + `review-time.jsonl`（3 行）；拒收 0（无 `ai-rejects.jsonl`） |
| `ai-testcase-lab/reports/similarity-threshold.md` | 6 节：标注对得分 / 0.85 混淆矩阵 / 最佳阈值 / 每个阈值的误判数 / pilot 影响预览 / 结论 |
| `week09/day59/01-实验设计笔记.md` | 293 行：六章（实验设计 / 基线组 / 实验组 + 盲评 / 阈值实验 / 今日 3 题 Q137–Q139 / 今日问答 5 题）+ 偏差与局限 |
| `题库/QA-索引.md` | Q137–Q139 已同步（总 **139** 条；均 🔁） |

## 实测结果

| 动作 | 结果 |
|---|---|
| `python src/experiment.py baseline 1 2 3` | 3 轮 × 15 条；用时 R1 **39.6** / R2 **37.7** / R3 **34.0** min；覆盖：R1 A 5/9·B 5/9·C 5/9；R2 A 6/9·B 5/9·C 6/9；R3 A 6/9·B 5/9·C 5/9 |
| `python src/experiment.py ai 1 2 3` | 3 轮各 15 条、拒收 0；生成 R1 **8.9 s** / R2 **11.2 s** / R3 **16.4 s**；规则分布：R1 12 可直接 / 3 弃用；R2 12 / 3；R3 13 / 2（均无「修改后采用」） |
| `sheet` + 盲评 45 条 + `review 1 2 3` | 一致率 **R1 10/15（67%）· R2 10/15（67%）· R3 7/15（47%）→ 合计 27/45 = 60%**；人工可采纳率 15/15 = 100%（三轮）；复核用时 17.5 / 17.3 / 13.0 min |
| 分歧 18 条 | **A 类 8 条**（规则弃用 vs 人工可直接）：全是 C-001、`executable=0`、`coverage=5`（validity：6 条 5 + 2 条 4）、理由「步骤里没有可执行动作」→ `ACTION_RE` 没收录「导出 / 生成 / 检查 / 查询 / 读取 / 执行」等动词；**B 类 10 条**：7 条 validity=4（补了 403 / 400 / 409 等需求没写的状态码）总分 4.6 仍 ≥3.5 → 可直接采用；3 条 validity=5（步骤没写具体值 / 预期少断言）→ 规则看不出 |
| `python src/threshold_lab.py` | 10 对标注（2 重复 / 8 不重复）× 3 方法 × 17 阈值；**0.85 三方法都是 TP0 FP0 FN2 TN8**（召回 0%、无误杀）；最佳：2-gram 0.40（区间 0.35、0.40）、3-gram 0.30（0.20、0.25、0.30）、字集合 0.60（0.60）→ 均 TP1 FP0 FN1 |
| 影响预览（pilot 40 对，无标签） | 2-gram 2 → **11**（阈值 0.40）；3-gram 1 → **11**（0.30）；字集合 3 → **13**（0.60）；多标的是不是误杀**算不出来** |
| 阈值结论 | `B-001↔B-002` 三种方法下都比不重复的 `B-001↔B-004` 低（2-gram 0.116 < 0.316）→ 特征问题不是阈值问题；**`SIM_THRESHOLD` 保持 0.85 不动**，不改 rules / scoring / prompt；下一步扩标注（≥ 30 对、正例 ≥ 8）或三元组特征 |
| 提交 | `ai-testcase-lab` `a4ec196`（已推送，clean）；`qa-learning` 待提交 |

## 怎么跑

```bash
cd /d/work/ai-testcase-lab
python src/experiment.py baseline 1 2 3   # 人工 45 条 → 同一套规则 v0 打分 → human-r*.jsonl + human-time.jsonl
python src/experiment.py ai 1 2 3         # 真调 DeepSeek 3 轮 → ai-r*.jsonl + ai-time.jsonl（已存在默认跳过；--force 重跑）
python src/experiment.py sheet            # → review-r*.md（盲评，无规则分）+ review-r*.txt（待填）
python src/experiment.py review 1 2 3     # 合并盲评 → ai-r*-reviewed.jsonl + review-time.jsonl + 一致率
python src/threshold_lab.py               # → reports/similarity-threshold.md
```

> 跑法用 `python src/xxx.py`（脚本目录 `src/` 进 `sys.path`）；输出有 `↔` 时重定向加 `PYTHONIOENCODING=utf-8`；`--force` 重跑 AI 会覆盖已复核数据（默认跳过就是为了防手滑）。

## 今天踩的坑 / 注意

- **人工表单 = 每需求恰好 5 条、4 列半角 `|`、不许表头行 / 占位行**：占位行 `前置 | 步骤 | 预期 | 场景标签` 会被当用例（标签不在清单）→ 整轮不落盘；`## REQ-A-001 9.5 min` 的分钟数必须 > 0。
- **三轮同一需求写得像不是问题**：查重只在**同一轮同一需求**的 5 条之间做（`done` 每轮每需求重置），跨轮不查重；真正要防的是**轮内** 5 条换皮（会被查重命中 → 弃用，覆盖也上不去）。
- **人工基线也要用同一套规则 v0 打分**（同一把尺），不是「人写的就算对」。
- **盲评别打开 `ai-r*.jsonl`**（带规则 verdict，会锚定）；`review-r*.md` 故意不给 scores / verdict / reasons。
- **导入 / 合并都是「整轮不合格不落盘」**：不跳过坏行（否则 N=5 悄悄变成「有多少算多少」）；rejects 不静默丢。
- **`gen_seconds` 是秒、复核是分钟**：提效比的分母要先 `÷60` 统一单位（Day 60 算指标别踩）；只报生成秒会把提效比吹成几十上百倍。
- **一致率 60% 不是「规则没用」**：两类分歧分别指向 `ACTION_RE` 误伤（8 条 C-001）和「有效性 4 仍过 3.5 / 可执行性看不出细节」（10 条）→ 都是 v2 改点，今天协议冻结不改。
- **0.85 不动**：正例只有 2 个、best 并列区间宽、pilot 40 对 2→11 无标签、分数倒挂 → 特征问题不是阈值问题。
- **「准确率 80%」别当结论**：2 个正例 + 8 个 TN 撑出来的；看召回（TP0）和 FP（0）。
- **sync_qa 会用笔记覆盖题库里已存在题的答案**（状态保留题库现值）：所以改过答案的旧题，源笔记也得同步改，否则会被同步回去。

## 判据验收（#34 第 1/2 天）

| 判据 | 结果 |
|---|---|
| B1 实验设计预注册：`docs/experiment.md`（4 问 / 样本 / 分组 / 字段 / 指标公式 / 阈值实验 / 偏差含「已看过缺口表」） | ✅ 86 行；主样本 A-001 / B-001 / C-001，A-002 扩展；N=5 × 3 轮；冻结 commit 800ab45 |
| B2 人工基线：3 文件 × 3 需求 × 5 条 = 45 条；4 列；标签来自清单；分钟数 > 0；轮换顺序 | ✅ 导入校验全过（R1 39.6 / R2 37.7 / R3 34.0 min） |
| B3 `experiment.py` 四子命令；human / ai / reviewed 各 15 条；human-time 9 / ai-time 9 / review-time 3；防覆盖 + 拒收记录；盲评；一致率 | ✅ 拒收 0（无 `ai-rejects.jsonl`）；一致率 67% / 67% / 47% |
| B4 `reports/similarity-threshold.md` 6 节；`SIM_THRESHOLD` 仍 0.85；rules / scoring / prompt 未改 | ✅ |
| 笔记六章 + Q137–Q139 + 偏差/局限；体检 | ✅ 293 行；体检 10 项 OK |
| 今日问答 5 题 | **2 ✅ 3 ⚠️**（Q1 / Q3 对；Q2 / Q4 / Q5 半对 —— Q2 漏 B 类 7 条 validity=4 / v2 改法不对症；Q4 弃用进分母说反；Q5 样本小漏外推、limitation 对应不准） |
| 提交 | `ai-testcase-lab` `a4ec196` 已推送；`qa-learning` ⏳ 待提交（笔记 + README + PLAN + 题库） |

## 加练（12/29 周二早上做）

**用今天产出的三个时间文件算两种提效比**（Day 60 一上来就要用）：

- [x] 3 个轮次的基线 / 生成 / 复核耗时都打印出来 —— 12/29 实测：R1 39.6 min / 8.9 s / 17.5 min；R2 37.7 / 11.2 s / 17.3；R3 34.0 / 16.4 s / 13.0
- [x] 两种提效比各 3 个值 —— 纯生成 267.0× / 202.0× / 124.4×；端到端 2.24× / 2.16× / 2.56×；差在分母：纯生成只除生成（0.15–0.27 min），端到端除「生成 + 复核」（13–17.5 min）
- [x] 主指标写端到端 —— 复核（45 条盲评 17.5 / 17.3 / 13.0 min）是 AI 工作流的真实成本；只报纯生成会吹到 124–267×
- [x] 写成 / 没写成，卡在哪 —— ✅ 完成：`ai-testcase-lab/scripts/efficiency.py`；卡点：`print` 缩进在 `for` 外只打最后一轮（已改）+ 没打纯生成（已补）

> `reports/experiment/` 里已有 `human-time.jsonl` / `ai-time.jsonl` / `review-time.jsonl`；题目 + 提示代码见 Day59 手册 §12。注意 `gen_seconds` 是秒，要和 `review_minutes` 相加得先 ÷60。

## 明天（12/29 周二 Day 60 · #34 第 2/2 天）

**指标量化 + 可视化** —— 按 `docs/experiment.md` 公式算 5 个指标（3 轮均值 ± 样本标准差）+ 漏测率 + 规则一致率 + 提效比；产出指标脚本 / `reports/experiment-report.md` + 图（覆盖率、用时、一致率、阈值扫描）；README 第一屏能写「提效比 X、漏测率 Y」；把阈值结论写进 README。
