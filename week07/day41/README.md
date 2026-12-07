# Day 41 ｜ Page Object 分层：让「改一个定位器只改一处」（全天 6h）

> 12/07 周一｜重排表 **#23 第 1/3 天**（★ 项目 2 开工）

产出：

| 文件 | 内容 |
|---|---|
| `week07/day41/01-PageObject分层笔记.md` | 六章 + §九问答：三句话 / 与项目 1 对比 / BasePage 判据 / 四个坑 / 改一处记录 |
| `week07/project2/` | **今天的主体**，11 个文件（见下表） |
| `practice/01_why_force_is_bad.py` | 复现两个坑：`data-test` 挂在 img 上、`force=True` 的两副面孔 |

**`week07/project2/` 结构**：

```text
project2/
├── config/settings.py        # BASE_URL + TIMEOUT_MS（**不放账号**）
├── base/base_page.py         # goto / loc / click / fill / text_of / count_of / screenshot
├── pages/login_page.py       # open / login / error_text
├── pages/inventory_page.py   # items / item_names / badge / add_to_cart / go_cart / open_menu / logout
├── pages/cart_page.py        # item_names / quantities / go_checkout / continue_shopping
├── tests/test_smoke.py       # 2 条：登录成功 / 加购到购物车
├── conftest.py               # browser(session) + page(function)
└── pytest.ini                # testpaths + pythonpath = .
```

**跑一遍**：

```bash
cd /d/work/qa-learning/week07/project2
python -m pytest -q                       # 期望 2 passed

# 三条判据（都该是「无输出」）
grep -rn 'data-test' tests/               # 定位器不许出现在测试里
grep -rn 'page\.' tests/                  # 测试不许直接操作 page
grep -rnE '[A-Z][a-zA-Z]+Page\.' tests/   # 不引用 Page 的类常量
```

## 今天搞清的八点

1. **Page Object 三句话**：一个页面一个类 → 类里只有「元素怎么找」+「能做什么」→ 测试只调方法。
   它的价值和项目 1 的分层**同构**：`utils/api_client.py` ↔ `base/base_page.py`，`api/auth_api.py` ↔ `pages/login_page.py`。
2. **解耦是防守，业务词汇是进攻**。`LoginPage(page).login(u, p)` 比 3 行 `fill/click` 少改，也让人一眼看懂在测什么。
3. **`tests/` 不许出现定位器**（连 `Page.CONST` 也不行）。判据：`grep -rn 'data-test' tests/` 零命中，且测试只认识方法名（`go_cart()`）。
4. **Page 返回 locator，不返回值**。`count()` / `all_inner_texts()` 是**此刻快照**，`loc()` 给的是 locator，
   测试拿它配 `expect(...)` 才有自动重试。**今天第一版就栽在这里**：`assert item_count() == 6` 实跑得 `0 == 6`。
5. **`expect` 归测试，但 Page 可以返回 locator**。边界不在"谁调 expect"，在"**期望值写在哪**"——
   `expect(inv.badge()).to_have_text("1")` 里 `"1"` 是用例的，`badge()` 是 Page 的。
6. **`data-test` 存在 ≠ 能点**。`[data-test="open-menu"]` 挂着的是 `<img>`，真正的按钮是 `#react-burger-menu-btn`（BUTTON）。
   报错原文：`<button id="react-burger-menu-btn"> intercepts pointer events`。
7. **`force=True` 有两副面孔**：点 img 时"成功"（坐标正好压在 button 上，假成功）；点视口外的 logout 时报
   `Element is outside of the viewport`。**它跳过的是"可操作性检查"，不是"元素状态"**。
8. **账号是「测试数据」，不是「环境配置」**。判据：改它是在换运行环境（→ `settings.py`）还是换测试场景（→ 用例）。
   命名要语义化（`LOCKED`），不用 `USER1/USER2`。

## 备注（今天的坑）

- **`to_be_visible` 不看坐标**：菜单滑入时 `bounding_box.x = -276`，`is_visible()` 仍返回 `True`。
  真正把它点开的是 `click()` 的**自动等待**（滚动 + 等 stable），不是任何显式 wait。
- **`all_inner_texts()` 返回 list**，配 `expect(...).to_have_text(...)` 会报错——注意 **`actual` 的值是对的，错的是类型**。
  要么 Page 返回 `loc()`，要么测试改用 `assert x == [...]`。
- **耗时波动 2.3 倍**：同一份代码连跑三次 `3.89s / 4.76s / 10.95s`。都在 15s 上限内，但已经能看出公网 flaky 的苗头。
  **明天写到 5 条用例时要盯**：连续两次 > 10s 就把 `TIMEOUT_MS` 提到 20s。
- **`fill` 走的是动作超时（30s），不是 `expect` 的 15s**。改错定位器时看到的是 `Timeout 30000ms exceeded`，别以为是配置没生效。
- **`settings.py` 里删掉了 `USER/PASSWORD`**——它们从来没被引用过（`grep` 只有 `BASE_URL` 和 `TIMEOUT_MS` 命中）。

## 判据验收（重排表 #23 第 1/3 天）

| 判据 | 状态 |
|---|---|
| 骨架建成（config / base / pages / tests / conftest / pytest.ini） | ✅ 11 个文件 |
| `BasePage` 有 `goto/loc/click/fill/text_of/count_of/screenshot`，无业务元素 | ✅ |
| 三个 Page 类都有 `PATH` | ✅ |
| `python -m pytest` → `2 passed` | ✅ 实测 3 次（3.89s / 4.76s / 10.95s） |
| `grep -rn 'data-test' tests/` 无输出 | ✅ |
| 「改一处」：改 `#user-name` 过 → 改错失败 → 改回再跑过 | ✅ `2 passed in 2.23s` |
| 能说出 `force=True` 的两种结果 | ✅ 笔记 §4.2 |
| 笔记六章 + §九问答（5 题 3 对 2 错） | ✅ 187 行 |
| 题库 +3（Q083–Q085） | ✅ `sync_qa` 跑过，**88 → 91 条** |
| `git commit` | ✅ 3 个 commit（feat / docs / chore） |
| `PLAN.md` 三行 | ✅ 已更新到 Day 41 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/08 | 结构 | 把一段散落脚本抽成 Page Object（手册 §12，含 `remove` 方法） | ⬜ **12/08 早上 15 分钟做** | |
| 12/07 | 证据链 | 把 flaky 结论改写成给面试官看的 3 句话 | ✅ `练习/playwright/2026-12-05-flaky三句话.md` | 写的时候发现"190 条次 1 失败"说不出置信度 |
| 12/04 | trace | 从 `trace.zip` 读「失败前三问」 | ✅ | 把定位器和断言混为一谈 |

> **规则（12/03 定版）**：加练在**次日开工前**做，不占收工时间。

## 明天（12/08 周二）：项目 2 —— 5 条核心流程用例（6 h）

**#23 第 2/3 天**：用今天这套 Page 写满 5 条，**不再新增定位器**。

| # | 用例 | 断言要点 |
|---|---|---|
| 1 | 登录成功 | 跳 `/inventory.html` + 6 件商品 |
| 2 | 锁定用户登录 | 错误横幅含 `locked out` |
| 3 | 加购 | 角标 = `1` |
| 4 | 购物车 | 商品名 `Sauce Labs Backpack` + 数量 `1` |
| 5 | 登出 | 回登录页 |

**今晚 3 分钟思考题**：5 条里**哪一条最容易 flaky**？提示：`performance_glitch_user`、侧边菜单滑入、5 条共用登录。
