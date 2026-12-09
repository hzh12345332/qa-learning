# Day 43 ｜ 失败取证与重试：让「挂了的那次」留下证据（半天 3h）

> 12/09 周三｜重排表 **#23 第 3/3 天** —— **项目 2 封版 ★**

产出：

| 文件 | 内容 |
|---|---|
| `week07/day43/01-失败取证与重试笔记.md` | 五章 + 今日问答：截图 hook / 重试 / 覆盖坑 / 隔离三法 / 3 题 |
| `week07/project2/conftest.py` **改** | `pytest_runtest_makereport` 钩子：失败自动截图 + 文件名带时间戳 |
| `week07/project2/pytest.ini` **改** | 加 `reruns = 1`（全局最多重试一次） |
| `week07/project2/README.md` **新建** | 项目 2 封版说明（怎么跑 / 结构 / 判据 / 已知限制） |
| `week07/project2/requirements.txt` **新建** | 4 个依赖，让新机器 `pip install -r` 就能装 |
| ~~`tests/test_rerun.py`~~ ~~`tests/test_shot.py`~~ | **已删**——演示用，故意失败，不能留 |
| `.gitignore` **改** | 加 `week*/**/report/screenshots/`（截图是运行产物） |

**跑一遍**：

```bash
cd /d/work/qa-learning/week07/project2

python -m pip install -r requirements.txt
python -m playwright install chromium       # 新机器必做
python -m pytest -q                          # 期望 6 passed

# 三条判据（都该无输出）
grep -rn 'data-test' tests/
grep -rn 'page\.' tests/
grep -rnE '[A-Z][a-zA-Z]+Page\.' tests/
```

## 今天搞清的六点

1. **`pytest_runtest_makereport` 是唯一能统一挂"失败时做事"的地方**。用例里手写 `try/except` 只在你写的那条生效——pytest 6 条用例没有一条带。
2. **三个关键点**：`rep.when == "call"`（只抓用例本体失败）、`item.funcargs.get("page")`（拿现成 page）、
   `rep.sections.append(...)`（让截图路径出现在报告里）。
3. **`R..` 里的符号数 = 执行次数，不是用例数**。flaky 那条跑两次（第一次 `R`、重试后 `.`），另一条 `.`。
4. **重试总耗时 = 单次耗时 × (1 + reruns)**。同一个 `assert 1 == 2`：无前置 `0.29s`，带登录 `5.57s`，等超时 `48.73s`。
   **前置越重，重试越贵**——这就是不能全量开 `--reruns` 的原因。
5. **截图同名会被重试覆盖**：失败 3 次只留 1 张。加时间戳后 3 张（`..._161748072.png` / `..._161804493.png`）。
6. **数据隔离三法**：① 新 context（浏览器端）② 数据前缀（服务端不撞名）③ teardown 清理。
   saucedemo 只有 ① 用得上——它的购物车存在浏览器里。

## 备注（今天的坑）

- **`test.py` 这种文件会被忽略收集**：pytest 默认只收 `test_*.py` / `*_test.py`，`test.py` 不匹配，跑了也不报错，容易以为"我写了测试"。
- **演示代码必须删**：`test_rerun.py`（1 条必失败）+ `test_shot.py`（1 条 666 断言）留着会让全量跑出 `2 failed`，封版不能带。
- **`pytest --version` 不列插件**：要看插件得跑 `pytest --collect-only`（看 `plugins:` 行）或 `pytest --help | grep reruns`。
- **`pip install --dry-run` 别加 `-q`**：加了输出全空，等于只用了一半（看不到 `Would install ...`）。
- **新机器 `pip install playwright` 不会装浏览器**，还要 `python -m playwright install chromium`，否则报 `Executable doesn't exist`。

## 判据验收（重排表 #23 第 3/3 天）

| 判据 | 状态 |
|---|---|
| `conftest.py` 有 `pytest_runtest_makereport`，用例里没有 `try/except` 截图 | ✅ |
| 造一条必挂用例 → 终端出现 `---- 失败截图 ----` + 路径 | ✅ |
| 截图带时间戳；`--reruns 2` 后 **3 张图** | ✅ |
| `--reruns 2` 跑 flaky 用例 → `2 passed, 1 rerun` | ✅ |
| 能说出 `R..` 的含义（符号数 = 执行次数） | ✅ 笔记 §2.1 |
| `pytest.ini` 配了 `reruns = 1` | ✅ |
| 演示用例已删（`test_rerun` / `test_shot` / `test.py`） | ✅ |
| `project2/README.md` 有封版说明 | ✅ |
| `project2/requirements.txt` 存在且 `pip install -r` 可跑 | ✅ |
| `.gitignore` 挡住 `report/screenshots/` | ✅ |
| 笔记五章 + 今日问答（5 题 2 对 3 半对） | ✅ 166 行 |
| 题库 +3（Q089–Q091） | ✅ `sync_qa` 跑过，**94 → 97 条** |
| `6 passed` | ✅ 实测（14.68s / 19.96s） |
| `git commit` | ⏳ 待提交 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/10 | 性能 | JMeter 装起来，跑通第一个测试计划 | ⬜ **12/10 早上 15 分钟** | |
| 12/09 | 证据链 | 给 `test_remove` 的 4 条断言写"在证什么" | ✅ | 顺手发现：注释里写 `data-test` 会把判据破掉 |
| 12/08 | 结构 | 散落脚本抽 Page Object | ✅ `test_remove.py` | 卡在"断言什么" |

> **规则（12/03 定版）**：加练在**次日开工前**做，不占收工时间。

## 项目 2 封版（★ 里程碑）

| 项 | 结果 |
|---|---|
| 用例 | **6 条**（5 核心流程 + 1 移除） |
| 结构 | `base → pages → tests` 单向；`tests/` 里 grep 不到任何定位器 |
| 取证 | 失败自动截图（全页 + 时间戳），重试不覆盖 |
| 稳定性 | `reruns = 1` 兜底；公网耗时 14–48s（波动大，**不能跨天比**） |
| 文档 | `project2/README.md`（怎么跑 / 结构 / 判据 / 已知限制） |

## 明天（12/10 周四）：JMeter 基础（全天 6h）

**换赛道**：从 UI 自动化切到性能测试（#24 第 1/2 天）。

| 今天 | 明天 |
|---|---|
| 项目 2 封版 | **新项目**：JMeter 装起来，跑通第一个测试计划 |
| UI 层的失败取证 | 性能层的**指标**（TPS / RT / 并发） |
| 6 条 UI 用例 | 1 个能跑的性能脚本 |

**今晚 3 分钟思考题**：JMeter 和 Playwright 测的是同一样东西吗？
如果不同，**它们各自能发现什么对方发现不了的问题**？
