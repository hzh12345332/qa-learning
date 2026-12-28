# Day 58 ｜ 项目 3 ④：评分标准实现（下）+ 批量跑

**把「判卷机（scorer）」接到「出题机（DeepSeek）」上 —— 4 条需求 → 20 条 AI 用例 → 逐条打分 → 第一张指标表；顺手把 scorer 拆成 6 个模块，对比 3 种文本相似度。**

## 产物

| 位置 | 作用 |
|---|---|
| `ai-testcase-lab/src/rules.py` | `WEIGHTS` / `SIM_THRESHOLD` / 6 个正则（ACTION / EXPECT / BOUNDARY / PRECOND / CHANNEL / PATH） |
| `ai-testcase-lab/src/text_utils.py` | `norm` / `bigrams` / `case_text` / `similarity`（字符 2-gram Jaccard v0） |
| `ai-testcase-lab/src/validity.py` | 有效性：路径 / 细节词 / 疑似捏造 |
| `ai-testcase-lab/src/executable.py` | 可执行性：三要素 + 动作动词 + 前置/预期 |
| `ai-testcase-lab/src/coverage.py` | 覆盖贡献：先查重（0.85）→ 新场景 → 新边界 |
| `ai-testcase-lab/src/scorer.py` | 只编排：`load_requirements` / `verdict` / `score_case` / `main` |
| `ai-testcase-lab/prompts/v1.md` | Prompt v1（`<<REQ_ID>>` 等占位符；改了就 v2） |
| `ai-testcase-lab/src/generator.py` | 读 `.env` 的 key → 拼 prompt → 调 DeepSeek（`temperature=0.2`）→ 交 parser |
| `ai-testcase-lab/src/parser.py` | 去 json 围栏 → 取 `[ ]` → `json.loads` → 校验字段 / `scenario_tags`（取交集）→ `(cases, rejects)` |
| `ai-testcase-lab/src/batch.py` | 4 条需求 × 5 条：生成 → 解析 → 逐条打分（`done` 累积）→ 落盘 + 指标 |
| `ai-testcase-lab/src/similarity_lab.py` | 3 种文本相似度对比 → `reports/similarity-methods.md` |
| `ai-testcase-lab/reports/run-2026-12-26/results.jsonl` | 20 条：用例 6 字段 + `scores / total / verdict / dedupe_hit / reasons / prompt_version` |
| `ai-testcase-lab/reports/similarity-methods.md` | 10 对 × 3 方法对比表 |
| `week09/day58/01-生成与批量跑笔记.md` | 324 行：拆分 / 生成+解析 / 批量跑 / 相似度 / 今日 3 题 Q134–Q136 / 今日问答 5 题 |
| `题库/QA-索引.md` | Q134–Q136 已同步（Q134 ✅、Q135 🔁、Q136 🔁） |

## 实测结果

| 动作 | 结果 |
|---|---|
| `python src/scorer.py`（拆分后） | `判定一致: 6/9`（9 条 = 7 校准 + 2 加练）；输出与拆分前一致 |
| `python src/generator.py REQ-A-001 5` | 5 条、拒收 0（某一次；`temperature=0.2` → 每次不完全一样） |
| `python src/batch.py` | **20 条** → `reports/run-2026-12-26/results.jsonl`：A-001 5/0/0 · 100% · 56%；A-002 4/0/1 · 80% · 60%；B-001 5/0/0 · 100% · 67%；C-001 2/0/3 · 40% · 89%；拒收 0（5/0/0 = 可直接采用 / 修改后采用 / 弃用） |
| 弃用 2 类 | ① 查重命中：`REQ-A-002-G05`（与 G04 相似度 0.96）；② 规则误伤：`REQ-C-001` G01/G04/G05 可执行性 0（步骤里的「导出/写入/检查/校验」不在 `ACTION_RE` 词表） |
| `python src/similarity_lab.py` | 10 对 × 3 方法 → `reports/similarity-methods.md`；最高 0.621（字集合 B-001↔B-003），**全部 < 0.85** |
| 相似度结论 | 三种方法排序一致（字集合 > 2-gram > 3-gram）；手写判「重复」的两对只有 0.116 / 0.420（2-gram）、0.250 / 0.621（字集合）→ 文本相似度分不开「换皮重复」和「同场景新用例」→ 12/28–29 做方法 × 阈值实验 + 场景/边界特征 |
| 提交 | `ai-testcase-lab` `1ee6647`（已推送；`git status` clean 且与 origin 同步）；`qa-learning` day58 待提交 |

## 怎么跑

```bash
cd /d/work/ai-testcase-lab
python src/scorer.py                    # 9 条校准：判定一致 6/9
python src/generator.py REQ-A-001 5     # 真调 DeepSeek；key 在 .env（不进 Git）
python src/batch.py                     # 4 条需求 × 5 条 → reports/run-2026-12-26/results.jsonl
python src/similarity_lab.py           # 3 种方法 → reports/similarity-methods.md

# 只看非「可直接采用」的行
python -c "import json; [print(r['case_id'], r['scores'], r['verdict'], r['reasons']) for r in map(json.loads, open('reports/run-2026-12-26/results.jsonl', encoding='utf-8')) if r['verdict'] != '可直接采用']"
```

> Windows 重定向到文件时加 `PYTHONIOENCODING=utf-8`（gbk 下输出里的 `↔` 会报 `UnicodeEncodeError`）；跑法用 `python src/xxx.py`（脚本目录 `src/` 进 `sys.path`），`python -m src.scorer` 实测会 `ModuleNotFoundError: No module named 'coverage'`。

## 今天踩的坑 / 注意

- **手册参考跑的数字不能照抄**：这轮 A-002 是 **4 采用 / 1 弃用**，只有 G05 查重命中（与 G04 相似度 0.96）；手册参考跑那次是 3 / 2（G04/G05 0.89 / 0.96）。AI 输出不稳定，数字以自己 `results.jsonl` 为准。
- **查重是顺序依赖**：`done` = 同一需求、按生成顺序在前、已打分的用例；G04/G05 交换顺序 → 留下 G05；跨需求不互比（`existing` 按 `req_id`）。
- **0.85 是拍的**：10 对最高 0.621；三种方法都 < 0.85；且分布重叠（重复 B-001↔B-002 0.250 < 不重复 B-003↔B-004 0.500）→ 降阈值也不行；要做「方法 × 阈值」+ 场景/边界特征（12/28–29）。
- **Prompt 用 `<<...>>` + `replace`，不用 `str.format`**：模板里 JSON 的 `{}` 会被当占位符报错。
- **parser 的 `scenario_tags` 取交集**：混合标签只保留清单内的；交集为空才进 `rejects`（解析阶段就退回，不是评分段弃用）；`rejects` 返回/打印，不静默丢（防覆盖率虚高）。
- **`ACTION_RE` 词表误伤**：C-001 的 G01/G04/G05 因「导出/写入/检查/校验」不在词表 → 可执行性 0 → 弃用；先记差异，**别今天改词表**（改则 9 条校准 6/9 + 20 条结果全要重算，12/28 基线不可比；4 条需求上调词表易过拟合）。
- **`temperature=0.2` 不是 0**：每次结果会变；存原始输出 + `prompt_version`，12/28–29 每组跑 3 次取均值/方差。
- **key 加固**：`.env` 不进 Git、不 echo；`os.environ` 优先；没有 key 直接 `SystemExit`。

## 判据验收（#33 第 3/3 天）

| 判据 | 结果 |
|---|---|
| 拆分：`rules / text_utils / validity / executable / coverage / scorer` 6 个文件；`python src/scorer.py` 一字不差（6/9） | ✅ 拆分后仍 `判定一致: 6/9`，输出不变 |
| `prompts/v1.md` + `generator.py` + `parser.py`：`python src/generator.py REQ-A-001 5` 出 5 条（拒收有记录） | ✅ 5 条 / 拒收 0（某一次） |
| `src/batch.py`：4 条需求 → `reports/run-2026-12-26/results.jsonl`（20 条）+ 汇总 | ✅ 20 条；A-001 5/0/0 100% 56%；A-002 4/0/1 80% 60%；B-001 5/0/0 100% 67%；C-001 2/0/3 40% 89% |
| `src/similarity_lab.py` → `reports/similarity-methods.md` | ✅ 10 对 × 3 方法 |
| 笔记六章 + 今日 3 题（Q134–Q136） | ✅ 324 行；Q134–Q136 已同步（Q134 ✅、Q135 🔁、Q136 🔁） |
| 两个仓库都 commit / push；`.env` 没被提交 | `ai-testcase-lab` ✅ `1ee6647` 已与 origin 同步；`qa-learning` ⏳ 待提交（本 README + 笔记 + PLAN + 题库 + AGENTS.md）；`.env` 未进 Git |
| 今日问答 5 题 | **2 ✅ 2 ⚠️ 1 ❌**（Q1/Q3 对；Q2/Q4 半对；Q5 错 —— 加词表后是否还被否决判断反了，且说不清为什么先记差异、现在改规则会破坏什么） |
| 笔记体检（review_note.py） | ✅ 10 项 OK（L54/L189 两处半角冒号改后） |

## 加练（12/28 周一早上做）

用 `reports/run-2026-12-26/results.jsonl` 算出 4 条需求各自「**AI 没覆盖到的 `scenario_tags`**」（需求 tag 全集 − 生成用例用到的 tag 并集），列成一张表；表头写一句：「12/28 基线对照要先知道 AI 漏了哪些场景」。产物：`week09/day58/覆盖率缺口表.md`。

- [x] 4 条需求都列出「已覆盖 / 未覆盖」两个清单（未覆盖数 = 总数 − 已覆盖数）—— 12/28 实测：A-001 9 / 5 / 4 · 56%；A-002 10 / 6 / 4 · 60%；B-001 9 / 6 / 3 · 67%；C-001 9 / 8 / 1 · 89%（未覆盖数 = 总数 − 已覆盖数，全部对上；与 `batch.py` 覆盖率一致）
- [x] 能说出「覆盖率 56%」是怎么算出来的（覆盖 tag 去重数 ÷ 需求 tag 总数）—— A-001：用例用到的 5 个 tag ÷ 需求 9 个 = 55.6% ≈ 56%；口径 = 该需求 5 条生成用例（4 条需求共 20 条，含被弃用的）`scenario_tags` 并集
- [x] 写成 / 没写成，卡在哪 —— ✅ 完成（12/28）：`ai-testcase-lab/baseline.py` → `week09/day58/覆盖率缺口表.md`；卡点：① 一开始想用 list 相等判断覆盖，实际要「需求 tags ∩ 用例 tag 并集 = 已覆盖、差集 = 未覆盖」；② 脚本 `main()` 没调用 + 循环在函数外，只会写最后一条（已改）

## 明天（12/27 周日休息 → 12/28 周一 Day 59 · #34）

**实验设计 + 基线对照** —— 基线组：人工写用例（记耗时 / 场景数）；实验组：AI 生成 + 人工评审；相似度**方法 × 阈值实验** + 漏测率 / 提效比定稿；每组 3 次取均值/方差。
