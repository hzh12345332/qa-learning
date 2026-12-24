# Day 55 ｜ 项目 3 ①：需求梳理 + 三类数据源准备

**项目 3 启动：先定「喂什么数据、做成什么样」—— 需求梳理 + 数据集（4 条需求，三类来源，三种复杂度）。**

> 项目 3 的产物都在**独立仓库** `D:\work\ai-testcase-lab`（`github.com/hzh12345332/ai-testcase-lab`）；`qa-learning` 只放笔记 / README / 题库 / CI。

## 产物

| 位置 | 作用 |
|---|---|
| `ai-testcase-lab` 独立仓库（首次 commit `b3027f9`） | 项目 3 的简历项目仓库（public） |
| `docs/scope.md`（56 行） | 需求梳理九节：定位 / 为什么 / 输入 / 输出 / 流程 / 范围 / 实验计划 / 验收 / 风险（已确认 **DeepSeek**） |
| `data/requirements.md`（63 行，4 张卡） | 需求描述卡：`REQ-A-001` 登录与访问凭证 / `REQ-A-002` 添加购物车（模拟）/ `REQ-B-001` 直播间预约与开播提醒 / `REQ-C-001` 项目媒体按目录分桶落盘 |
| `data/requirements.jsonl`（4 行） | 脚本生成的机读数据集：**A×2、B×1、C×1；simple×2、medium×1、complex×1** |
| `data/sources.md`（8 行） | 来源 / 许可 / 脱敏记录（C 类 license = FSL-1.1-Apache-2.0） |
| `data/README.md`（47 行） | 数据字典 + 加需求步骤 + 校验规则 + 复杂度口径 + 合规 |
| `scripts/build_dataset.py`（88 行） | requirements.md → requirements.jsonl + 校验（6 字段必填 / A-B-C / 三档复杂度 / ID 唯一 / 正文非空） |
| `README.md`（15 行） | 项目首页最小版（定位 + 当前进度 + 目录） |
| `.gitignore` + 5 个 `.gitkeep` | `.env` 不进 Git；`prompts/ reports/ review/ sql/ src/` 空目录占位 |
| `week09/day55/01-项目3需求梳理与数据源笔记.md` | 150 行：加练 / 项目 3 是什么 + 需求梳理 / 三类数据源 / 数据集与脚本 / 今日 3 题 / 今日问答 5 题 |
| `题库/QA-索引.md` | Q125–Q127 已同步（总 **133** 条；Q125 🔁、Q126 ⬜、Q127 ⬜） |

## 实测结果

| 动作 | 结果 |
|---|---|
| 12/23 加练：`notify.py` 加 `junit_summary()` | 手机 #42 通知多一行 **`测试报告：19 条用例，失败 0 条`**；commit `29f1897` |
| `python scripts/build_dataset.py` | `OK: 4 条需求 | 来源 A,B,C | 复杂度 complex,medium,simple` |
| `data/requirements.jsonl` | 4 行，与 `requirements.md` 一致（临时副本重跑 diff 一致） |
| `ai-testcase-lab` 首次 push | `b3027f9 project3 #32: 需求梳理 + 三类数据源（数据集）`；`.env` 未进 Git（`git check-ignore` 命中） |
| DeepSeek key | 新申请一个，写 `.env` → `DEEPSEEK_API_KEY`（`.gitignore` 忽略，未泄露） |

## 怎么跑

```bash
cd /d/work/ai-testcase-lab
python scripts/build_dataset.py     # 改完 requirements.md 后重跑
git status -sb
```

> 加需求：在 `data/requirements.md` 贴一张卡（`=== REQ-X-NNN ===` + 头部 + **空行** + 正文 6 段）→ 跑脚本 → `requirements.md` 和 `requirements.jsonl` 一起提交。

## 今天踩的坑 / 注意

- **三类数据源 + 三种复杂度都要覆盖**：A 公开接口文档 / B 熟悉业务（脱敏自撰）/ C 公开需求数据集（GitHub issue）；simple / medium / complex
- **需求描述卡**：头部 6 字段（`source_type` `source_url` `license` `complexity` `scenario_tags` `title`）+ 正文 6 段（角色 / 目标 / 主流程 / 业务规则 / 异常·边界 / 验收标准）；**头和正文之间必须空一行**
- **A 类（接口文档）**：文档没写的规则（密码规则、错误码）要么删、要么标「待验证」；别把假设写成事实；DummyJSON 的 cart 是**模拟接口不落库**，`products` 元素是 `{id, quantity}`
- **C 类挑 issue**：搜 `is:issue is:open label:enhancement …`，挑**需求/feature**（不是进度台账 / 活动公告）；能被自己改写成 6 段；记 license（FSL-1.1-Apache-2.0 是 source-available、非 OSI 开源、禁止竞争性使用，学习/非竞争可用）
- **B 类用直播运营**：写「直播间预约与开播提醒」，脱敏（无公司名/账号/真实数据）
- **key 不进 Git**：`.env` + `.gitignore`；`git add` 前先 `git status` 确认没有 `.env`
- **空目录**：Git 不跟踪空目录 → 放 `.gitkeep`
- **新仓库要 `git push -u origin main`**（首次）
- 需求卡里的示例（`**角色**…`）要和你**实际**写的卡一致，别留手册旧例子

## 判据验收（重排表 #32 第 1/2 天）

| 判据 | 结果 |
|---|---|
| 三类数据源 A/B/C 各 ≥1 条 | ✅ A×2（登录 / 购物车）、B×1（直播预约）、C×1（媒体分桶） |
| 三种复杂度 simple/medium/complex 全覆盖 | ✅ simple×2、medium×1、complex×1 |
| `build_dataset.py` 校验通过 | ✅ `OK: 4 条需求 | 来源 A,B,C | 复杂度 complex,medium,simple` |
| `docs/scope.md` 九节 | ✅（含 API 已确认 DeepSeek） |
| 大模型 API | ✅ DeepSeek 新 key 写 `.env`（不进 Git） |
| `ai-testcase-lab` 首次 push | ✅ `b3027f9`（`.env` 不在仓库） |
| 今日 3 题（Q125–Q127） | ✅ 题库 133 条 |
| 今日问答 5 题 | **2 ✅ 3 ⚠️**（Q1 FSL 说成「不许商用」；Q3 把 `req_id` 当去重依据；Q4 把「3 个需求」和「重复 3 次」混了） |

## 加练（12/24 周四早上做）

给 `ai-testcase-lab/scripts/build_dataset.py` 加两条校验（见 Day55 手册 §12）：① `source_type` 与 ID 前缀一致（`REQ-A-*` 必须是 A）；② `scenario_tags` 至少 2 个标签。

- [x] 正常数据：`python scripts/build_dataset.py` 仍 `OK: 4 条需求 …`
- [x] 故意改错某条 `source_type`（或 ID 前缀）→ `校验失败：` 且退出码 1；改回 → 又 OK（12/24 实测：报「source_type 要是 A/B/C」+「id 与 source_type 不匹配」，改回 → OK）
- [x] 写成 / 没写成，卡在哪（✅ 完成，commit `9181d42`）
- [x] 同时把 `data/README.md` §4 那句「（12/24 加练后补上）」去掉

## 明天（12/24 周四 Day 56 · #32 收尾 + #33 起）

**数据清洗 + 评分维度定 3 个** —— 清洗：去重 / 脱敏复查 / 复杂度复核 / 标签补齐；评分标准：**3 个维度 + 权重 + 0–5 分判据** → `docs/scoring.md`。
（思考题：第 7 章 4 个维度砍成 3 个，砍哪个？为什么？）
