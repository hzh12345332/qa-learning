# Day 42 ｜ 5 条核心流程用例：从「能跑」到「跑得住」（全天 6h）

> 12/08 周二｜重排表 **#23 第 2/3 天**

产出：

| 文件 | 内容 |
|---|---|
| `week07/day42/01-五条核心流程用例笔记.md` | 五章 + 今日问答：5 条地图 / fixture 判据 / 断言选择 / 隔离实验 / 3 题 |
| `week07/project2/tests/test_flows.py` | **今天的本体**：5 条核心流程（登录 / 锁定 / 加购 / 购物车 / 登出） |
| `week07/project2/tests/test_remove.py` | 加练：移除商品（4 条断言，含前置与结果） |
| `pages/login_page.py` **+2 方法** | `error()` / `login_button()`（都返回 locator） |
| `pages/cart_page.py` **+2 方法** | `badge()` / `remove(slug)` |
| ~~`tests/test_smoke.py`~~ | **已删**——2 条被 `test_flows.py` 完整覆盖 |

**跑一遍**：

```bash
cd /d/work/qa-learning/week07/project2

python -m pytest -q                                  # 期望 6 passed
python -m pytest tests/test_flows.py -q              # 只跑今天的 5 条

# 三条判据（都该是「无输出」）
grep -rn 'data-test' tests/
grep -rn 'page\.' tests/
grep -rnE '[A-Z][a-zA-Z]+Page\.' tests/
```

> **注意**：测试必须用 `python -m pytest` 跑，**不要** `python tests/test_flows.py`。
> 后者会把 `tests/` 而不是项目根加进 `sys.path`，报 `ModuleNotFoundError: No module named 'pages'`。

## 今天搞清的八点

1. **5 条用例只让 Page 层长了 2 个方法** —— 这是"昨天设计够用"的证据。如果长了 10 个，说明同一个元素被多个 Page 重复定义。
2. **fixture 的判据不是"前置几行"，是"前置的形态"**。1 个 Page 方法 → 显式写；跨多个页面 → 看重复；有 teardown / 要参数化 → 必须抽。
3. **fixture 的收益不是省行数**，是四样：声明依赖、**错误分层**（`ERROR at setup` vs `FAILED`）、teardown、参数化。
4. **断言五选一**：跳转用 `to_have_url`，数值用 `to_have_count`，完整用 `to_have_text`，片段用 `to_contain_text`，存在用 `to_be_visible`。
5. **`to_contain_text` 稳不稳，取决于片段选什么**：片段不含前缀 → 前缀变了也不挂；含前缀 → 一样脆。片段也不能太短（`locked out` 会被 `unlocked` 误匹配）。
6. **登录失败要证两件事**：错误横幅出现 **+ 仍停在登录页**（URL 还是根、登录按钮还在）。只证横幅，分不清"失败但跳走了"。
7. **`new_context()` 隔离 cookie / localStorage / 缓存三样**，等价于"换了个刚打开的浏览器"。
8. **最危险的不是测试挂了，是它绿得没道理**。共用 context 时，把 `test_remove` 的加购注释掉它反而通过——因为 `test_03` 加的货还在车里。**通过的理由变成了别人的副作用。**

## 备注（今天的坑）

- **`assert page.url == ...` 是立即比**：点完 Login 那一瞬间 URL 还没变，直接挂。和 Day 41 的 `assert item_count() == 6` 是同一个坑换了张脸。
- **整句断言脆**：`to_have_text("Epic sadface: Sorry, ...")` —— 站点把前缀改成 `Error:`、句号改感叹号，都会挂，但功能没坏。
- **`not_to_be_visible()` 的通过条件太宽**：元素不存在算过，存在但被 CSS 藏起来也算过。要证"真的没了"，用 `to_have_count(0)`。
- **`python tests/xxx.py` 跑不了测试**：`sys.path[0]` 是**脚本所在目录**（`tests/`），不是当前目录。`pytest.ini` 里的 `pythonpath = .` 只有 pytest 认。
- **`login(*LOCKED)` 的星号不能丢**：`LOCKED` 是元组，丢星号就变成一个参数，报 `TypeError`。
- **耗时波动很大**：5 条单独跑 `20.76s`；6 条跑过 `21.79s` 也跑过 `35.01s`。**不能拿今天的耗时对比昨天的**，只能跟同一天的另一次比。

## 判据验收（重排表 #23 第 2/3 天）

| 判据 | 状态 |
|---|---|
| `tests/test_flows.py` 有 5 条用例 | ✅ |
| `python -m pytest` → `6 passed` | ✅ 实测多次（20.76–35.01s） |
| 总耗时 **< 30s** | ⚠️ 20.76s ✅ / 35.01s ❌（公网波动，见备注） |
| `grep -rn 'data-test' tests/` 无输出 | ✅ |
| `grep -rn 'page\.' tests/` 无输出 | ✅ |
| Page 层只新增 **2 个方法** | ✅ `error()` / `login_button()` |
| 隔离实验：正常 `6 passed` → 改 scope 后 `1 failed` → 改回 `6 passed` | ✅ |
| `test_isolation.py` 已删除 | ✅ |
| `test_smoke.py` 已删除（被覆盖） | ✅ |
| 笔记五章 + 今日问答（5 题 4 对 1 半对） | ✅ 154 行 |
| 题库 +3（Q086–Q088） | ✅ `sync_qa` 跑过，**91 → 94 条** |
| `git commit` | ⏳ 待提交 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/09 | 证据链 | 手册 §12：给 `test_remove` 补"应该有的断言"，每条写"在证什么" | ⬜ **12/09 早上 15 分钟** | |
| 12/08 | 结构 | 散落脚本抽 Page Object（4 个方法） | ✅ 顺手做成了 `test_remove.py` | 卡在"断言什么"，不是"怎么抽" |
| 12/07 | 证据链 | flaky 结论改写成 3 句话 | ✅ `练习/playwright/2026-12-05-flaky三句话.md` | 说不出置信度 |

> **规则（12/03 定版）**：加练在**次日开工前**做，不占收工时间。

## 明天（12/09 周三）：失败截图 + 重试 + 数据隔离（**半天 3h**）

**#23 第 3/3 天**——项目 2 收尾。

| 今天 | 明天 |
|---|---|
| 5 条能跑 | 挂了能**自动留证据**（截图 + trace） |
| 用 `new_context()` 隔离（只验证了有效） | **讲透**三种隔离：context / 数据前缀 / teardown 清理 |
| 失败报一行 `TimeoutError` | 失败自动重试 + 标 `flaky` |

**今晚 3 分钟思考题**：5 条里**哪一条最可能 flaky**？给一个能验证它的实验。
（提示：`performance_glitch_user`、侧边菜单滑入、公网耗时波动）
