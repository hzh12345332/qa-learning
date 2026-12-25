# Day 56 ｜ 项目 3 ②：数据清洗 + 评分维度定 3 个

**把数据洗干净（场景清单可数可判）+ 把判卷标准写死（3 维度 / 40-30-30 / 0–5 判据 / 一票否决）—— 明天照着写评分器。**

## 产物

| 位置 | 作用 |
|---|---|
| `ai-testcase-lab/data/requirements.md`（清洗后） | 4 条需求；`scenario_tags` 改成**具体场景清单**（A-001 9 个 / A-002 10 个 / B-001 9 个 / C-001 9 个）；B-001「N 分钟」→ 15 分钟；A-001「用户名或密码错误」标（待验证） |
| `ai-testcase-lab/data/requirements.jsonl` | 脚本重生成（`newline="\n"`），与 md 一致 |
| `ai-testcase-lab/data/README.md` | `scenario_tags` 字段说明改为「具体场景清单（可逐条判断），每条 4–10 个」 |
| `ai-testcase-lab/scripts/build_dataset.py` | 12/24 加练：加 **id 前缀与 `source_type` 一致**、**`scenario_tags` ≥ 2** 两条校验；`write_text` 加 `newline="\n"` |
| `ai-testcase-lab/docs/scoring.md`（v1） | 3 维度：**有效性 40% / 可执行性 30% / 覆盖贡献 30%**（砍「缺陷发现潜力」）；每维 0–5 分判据 + 打分步骤；总分 = Σ(分×权重)；**≥3.5 可直接采用、2.0 ≤ 总分 < 3.5 修改后采用、<2.0 弃用**；**一票否决：有效性 = 0 或 可执行性 = 0 → 弃用**；去重相似度 0.85（待实验） |
| `ai-testcase-lab/review/calibration-cases.md` | 3 条手写校准样例：CAL-001 好 → 5.0 可直接采用；CAL-002 捏造 → 3.0 但有效性 0 否决 → 弃用；CAL-003 含糊 → 2.5 但可执行性 0 否决 → 弃用 |
| `week09/day56/01-数据清洗与评分标准笔记.md` | 191 行：加练 / 数据清洗（含实际改动）/ 场景标签 / 评分标准 / 校准 + smoke / 今日 3 题 / 今日问答 5 题 |
| `题库/QA-索引.md` | Q128–Q130 已同步（总 **136** 条；Q128 🔁、Q129 🔁、Q130 ✅） |

## 实测结果

| 动作 | 结果 |
|---|---|
| 12/24 加练：`build_dataset.py` 两条校验 | 正常 `OK: 4 条需求 \| 来源 A,B,C \| 复杂度 complex,medium,simple`；改错 `source_type` → 报「source_type 要是 A/B/C」+「id 与 source_type 不匹配」；`scenario_tags` <2 → 报「至少要有 2 个」；改回 → OK（commit `9181d42`） |
| `python scripts/build_dataset.py` | `OK: 4 条需求 | 来源 A,B,C | 复杂度 complex,medium,simple` |
| DeepSeek API smoke | HTTP 200：`choices[0].message.content = "pong 🏓"`、`usage` 10 tokens（**请求用 `deepseek-chat` 可通；返回的 `model` 显示 `deepseek-flash`**——服务端映射，不是错） |
| 校准样例 | CAL-001 `5.0` 可直接采用；CAL-002 `3.0` → 有效性 0 一票否决 → 弃用；CAL-003 `2.5` → 可执行性 0 一票否决 → 弃用 |
| `ai-testcase-lab` 提交 | `e820306`（清洗 + scoring v1 + 校准 + smoke 通过）；随后 scoring §4 / calibration 的「可执行性 = 0 否决」修订（见最新 commit） |

## 怎么跑

```bash
cd /d/work/ai-testcase-lab
python scripts/build_dataset.py          # 改完 requirements.md 后重跑

# DeepSeek smoke
set -a; source .env; set +a
curl -s https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"ping"}],"max_tokens":8}'
```

## 今天踩的坑 / 注意

- **类别词（`异常` / `边界`）不能当场景标签**：要**具体、可逐条判断**（4–10 个/需求）；「取消后重新预约」是**状态流转新场景**（前置状态不同），不算「取消预约 + 预约成功」的重复
- **场景清单从需求正文里找全**：`refreshToken 换新 / 失效`、`expiresInMins 边界`、`projects_root 不可达` 都容易漏；漏了 = 覆盖率分母里没有它
- 别把 `projects_root 不可达` 加到 **`title` 行**（放错位置脚本不报错，只查 title 非空）→ 在 `scenario_tags` 行
- 改了 `requirements.md` 要**重跑 `build_dataset.py`**，否则 `jsonl` 还是旧标签
- **权重管相对重要性，底线规则用一票否决**：`0×0.4+5×0.3+5×0.3=3.0` 本来是「修改后采用」，但有效性 0 → 弃用；`可执行性=0`（完全无法复现）同理
- **覆盖贡献永远相对「已有用例」**：`带错误 token → 401` 对应清单里 `无效或过期 token（401）` 场景 —— 未覆盖 = 5，已覆盖再补新边界 = 3–4
- 校准样例要**专门写**（好 / 捏造 / 含糊 三条），不要拿第一周的 100 条旧用例（不同需求、不同格式）
- 改 `docs/scoring.md` ↔ 改 `review/calibration-cases.md` ↔ 改笔记 要**同步**（CAL-003 判定从「修改后采用」变「弃用」）
- `.env` 的 key 不要 `echo` / 贴出来；`source .env` 需 LF 换行

## 判据验收（#32 收尾 + #33 第 1/3 天）

| 判据 | 结果 |
|---|---|
| 数据清洗（完整性 / 脱敏 / 复杂度 / 待验证） | ✅ B-001 15 分钟；A-001（待验证）标注；B/C 脱敏无公司名、真实账号、真实数据；复杂度 A×2 simple、B medium、C complex |
| 场景清单 | ✅ 4 条需求各 9–10 个具体场景（可逐条判断覆盖） |
| `docs/scoring.md` v1 | ✅ 3 维 + 权重 40/30/30 + 0–5 判据 + 总分 + 一票否决 + 去重 |
| 校准样例 | ✅ 3 条（5.0 采用 / 3.0 弃用 / 2.5 弃用） |
| DeepSeek smoke | ✅ 200 `pong 🏓` |
| 今日 3 题（Q128–Q130） | ✅ 题库 136 条 |
| 今日问答 5 题 | **4 ✅ 1 ⚠️**（Q5 把「带错误 token」当成清单里没有的场景——它对应 `无效或过期 token（401）`） |

## 加练（12/25 周五早上做）

用 `REQ-B-001`（直播间预约）**手写一条好用例**按 3 维判据打分 + 一条「只测主流程」的看哪个维度掉分（见 Day56 手册 §12）：

- [x] 好用例总分 ≥ 3.5，每个维度打分理由写得出（`CASE-B-001` 有效性 4 / 可执行性 5 / 覆盖贡献 5 → 4.6 可直接采用）
- [x] 只测主流程的用例：能说出哪个维度低分、为什么（`CASE-B-002` / `CASE-B-003` 同场景 → 查重命中 → 弃用；`CASE-B-004` 同场景换皮 → 覆盖贡献 2 → 总分 3.7 → 封顶「修改后采用」）
- [x] 写成 / 没写成，卡在哪 —— **已完成（12/25 早上）**：`review/calibration-cases.md` 样例 4–7 + `docs/scoring.md` v2（查重命中直接弃用、覆盖贡献 ≤ 2 封顶）；**遗留**：查重「相似度 > 0.85」是手写假设（规则 v0 实算只有 0.1–0.4）→ 12/26 定相似度方法 / 12/28–29 做阈值实验

## 明天（12/25 周五 Day 57 · #33 第 2/3 天）

**评分标准实现（上）** —— **上午半天（约 3h）只做评分器**：把 `docs/scoring.md` 翻译成 `src/scorer.py`（3 维度规则打分 + 加权总分 + 判定 + 一票否决），用 3 条校准样例验证（好 5.0 / 捏造弃用 / 含糊弃用）；下午有事；**12/26 集中做「实现（下）+ 批量跑」**。
