# Day 37 ｜ 项目 1 收尾：Allure 报告 + README（**M2 达成**）

产出：

| 文件 | 内容 |
|---|---|
| `week06/project1/README.md` | 六段（这是什么 / 前置条件 / 三条命令 / 报告在哪 / 目录分层 / 已知限制） |
| `week06/project1/pytest.ini` | 项目自带：`testpaths = testcases`、`pythonpath = .`，让 `project1/` 能单独拷走 |
| `week06/project1/requirements.txt` | 补 `allure-pytest==2.16.2`（**新机器第①条命令要装它**） |
| `week06/project1/conftest.py` | `pytest_runtest_makereport` 里加 `allure.attach` —— 失败时把请求快照挂进报告 |
| `week06/project1/api/auth_api.py` | `login` / `me` 挂 `@allure.step`（报告里出步骤树） |
| `week06/project1/run_all.sh` | 每环境一个 `--alluredir`，循环外 `allure generate` 出两份报告 |
| `testcases/*.py` | 18 条用例补齐 `@allure.feature` + `@allure.title` |

**跑一遍**：

```bash
cd /d/work/qa-learning/week06/project1

pip install -r requirements.txt                                   # ① 依赖
python -m pytest --alluredir=reports/allure-results               # ② 18 passed
allure generate reports/allure-results -o reports/allure-report --clean   # ③ 出报告
allure serve reports/allure-results                               # 快速预览
```

## 今天搞清的九点

1. **Allure 是三个零件**：JDK（跑 CLI）/ `allure-commandline`（JSON → HTML）/ `allure-pytest`（pytest 里写 JSON）。
   **缺插件的症状最坑**：`--alluredir` 不报错，但目录是空的。
2. **`serve` ≠ `generate`**：`serve` 起临时 HTTP 服务（关掉就没），`generate` 产静态目录（**能拿走**）。M2 要的是后者。
3. **`--alluredir` 不写进 `addopts`**：`addopts` = "每次跑都附加"，会让 `--collect-only`、单条调试也生成报告，污染正式历史。
4. **`--clean` 不能省**：省了会出现「我明明删了用例，报告里还有」。
5. **装饰器分工**：`@allure.feature` 是分组树（鉴权 / 商品），`@allure.title` 是**人话标题**（替换函数名），`@allure.step` 包在**业务动作**上。
6. **两个 `@allure.feature` = 假 feature**：那条用例会被同时算进两个分组，Behaviors 总数虚高（实测 21 > 18）。跑测试不会报错，**只能看报告发现**。
7. **请求快照进报告**：`rep.sections.append` 之后加 `allure.attach(snapshot, name="请求快照", attachment_type=TEXT)`。附件实测内容是 `POST https://dummyjson.com/auth/login -> 200`。
8. **M2 的三条命令不是凑的**：`pip install -r` / `pytest --alluredir` / `allure generate`。
   **JDK 和 allure CLI 是"环境"，不算进三条命令**，但必须写进 README 前置条件。
9. **`git clone` 只克隆已提交的内容** —— 先 commit 再 clone，否则测的是半个项目，**M2 会假通过**。

## 备注（今天的坑）

- **`requirements.txt` 漏了 `allure-pytest`**：本机已装所以测不出来，但新机器上第①条命令装完，第②条会生成**空目录**。这条是"只在我机器上能跑"的典型。
- **`--alluredir` 传了 MSYS 路径**（`/g/DSH/...`）→ Python 把它当相对盘符 → 去建 `D:\g` → `PermissionError: [WinError 5]`。**用相对路径或 `G:/...`**。
- **`test_product_detail` 上写了两个 `@allure.feature`**：第二个本该是 `title`，结果报告里多出一个假的 feature 分组。
- **`setx PATH` 会截断到 1024 字符** → `python`/`git`/`node` 全没。加 PATH 用 `~/.bashrc` 或 GUI。
- **README 第一版是"清单不是说明书"**：六段都在，但缺"判据"（每条命令跑完应该看到什么）。补上判据之后才可用。

## 硬指标验收（**M2**）

**M2 原话**：「项目 1 能在**新机器**上 **3 条命令**跑起来，出 Allure 报告。」

| 考点 | 实测（clone 出来的干净副本，commit `f984a4d`） | 结论 |
|---|---|---|
| 新机器 | 5 个关键文件都在（含 `data/login.csv`） | ✅ |
| 3 条命令 | ④⑤⑥ 逐条成功，没有第四条 | ✅ |
| 出 Allure 报告 | `index.html` 存在，2.2 MB | ✅ |
| 用例 | `18 passed in 31.40s`，67 个结果文件 | ✅ |

**报告本身**：

| 项 | 值 |
|---|---|
| 用例数 | 18（100% passed） |
| 分组 | **2 个 feature**：商品 10 / 鉴权 8 |
| 裸函数名 | **0 条**（18 条全有人话标题） |
| 失败现场 | 请求快照附件 ✔ |

> **M2 达成**。欠的只有一件：**真·新机器上联网 `pip install`** —— 周六 12/05 自跑一遍补上（笔记 §5.3 已标注）。

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/02 | 断言 | 把覆盖矩阵变成一条自动断言（`test_coverage.py` 断言五类每类 ≥1 条） | ⬜ **顺延 12/03 开工前 15 分钟** | |

> 本周：11/30 Shell ✅｜12/01 SQL ✅｜12/02 断言 ⬜ → 明天开工前补。
> **题目要的东西**（手册 §12）：`data/coverage.csv`（api + kind 两列）+ 一条用例断言 `KINDS` 全被覆盖。
> **它守的不是被测系统，是用例设计本身** —— 面试里叫「测试资产的元测试」。

## 明天（12/03 周四）：Playwright 基础 + 8 种定位

**项目 1 收工，换战场。** 从接口到浏览器：

| 今天 | 明天 |
|---|---|
| `requests` + pytest | Playwright |
| 断言响应 JSON | 断言页面元素 |
| 报告看附件 | 报告看**截图** |
| `api/` 接口对象层 | `pages/` **Page Object** |

**判据**：能用 8 种定位方式（`get_by_role` / `get_by_text` / `get_by_label` / CSS / XPath …）定位同一个元素，并说清**优先用哪个、为什么**。

**今晚 3 分钟想一件事**：

> 接口里 `/auth/login` 是一个**字符串**，写错了立刻 404。
> 网页里一个"登录按钮"可能是 `<button>`、可能是 `<div class="btn">`、可能是 `<input type="submit">`。
> **它没有"路径"** —— 你怎么可靠地找到它？
>
> 8 种定位是工具。**第 9 种是「跟开发商量加 `data-testid`」** —— 那才是工程答案。

**明天第一件事：补加练（15 分钟）**，然后开工。
