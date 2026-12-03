# Day 38 ｜ Playwright 入门：8 种定位与第 9 种

产出：

| 文件 | 内容 |
|---|---|
| `week06/day38/01-Playwright八种定位笔记.md` | 289 行 · 八章（三层结构 / locator 懒 / 8 种定位 / strict / 优先级 / 自检 10 题 / 3 题） |
| `practice/01_first.py` | 第一个脚本：`browser` / `context` / `page` 三层，打印标题 |
| `practice/02_locators.py` | 本地 `set_content` 造的页面，9 条定位各打一次（6 在按钮 / 2 在输入框 / 1 在图片） |
| `practice/03_sauce_login.py` | `set_test_id_attribute("data-test")` 前后 count **0 → 1** |
| `practice/04_sauce_cases.py` | 3 条能跑的 saucedemo 用例（登录 / 被锁用户 / 加购角标） |
| `practice/05_diag.py` | 诊断脚本：打印 URL / 标题 / 横幅 / 商品数（排查用） |
| `week06/project1/data/coverage.csv` | 补 12/02 加练：18 条用例的 `method,api,kind` |
| `week06/project1/testcases/test_coverage.py` | 五类覆盖守门断言（删「无权限」行会变红并点名） |

**跑一遍**：

```bash
cd /d/work/qa-learning/week06/day38/practice

python 01_first.py                       # 弹浏览器 → 打印 Swag Labs
python 02_locators.py                    # 9 行命中数
python 03_sauce_login.py                 # count: 0 → count: 1
python 04_sauce_cases.py                 # 用例 1/2/3 ✅ 通过
```

## 今天搞清的九点

1. **三层结构**：`browser`（进程）/ `context`（隔离身份：cookie 缓存 localStorage 各自独立）/ `page`（标签页）。
   **context 才是并发测试的关键**：两个用户 = 两个 context，互不串味；Selenium 时代要开两个浏览器窗口。
2. **locator 是懒的**：`page.get_by_role(...)` 那一刻什么都没查，`click()` 才去 DOM 里现找。
   存的是**查询条件**不是元素 —— 所以页面重渲染把节点换掉也不怕，这就是**不用写 sleep** 的根本原因。
3. **8 种定位是按「问题」分的，不是按「元素」分的**：一个元素最多同时具备几种。
   本地那个 `<button>` 命中 6 处（role / text / title / test_id / css / xpath），另外 2 种落在输入框（label / placeholder），1 种落在图片（alt）。
4. **`get_by_label` 只认三样**：`<label for>` / 包裹控件的 `<label>` / `aria-label`。
   页面上一行 `<div>用户名</div>` 看着像标签，语义上什么都不是 → 实测 `label: 0 / text: 1`。
   **这也是为什么真实项目里大量定位最后落到 `data-test`**：不是测试偷懒，是页面语义缺失。
5. **strict mode violation**：命中多个元素时 Playwright **拒绝替你猜**，直接报错并列出全部候选（报错里还附了 `.first` / `.nth(i)` 的修法）。
   **判据：秒报**（对比：元素找不到会等满 30s 才 `TimeoutError`）。
6. **`get_by_test_id()` 默认找 `data-testid`**，saucedemo 用的是 `data-test` → 配置前 `count: 0`，`set_test_id_attribute("data-test")` 之后 `count: 1`。
   配置类的东西在 `new_page()` 之前定好。
7. **第 9 种定位 = 工程答案**：8 种技术手段用尽（dynamic class、无 role、无 test-id）之后，答案是「跟开发商量加 `data-test`」。
   6 个完全相同的 `<button>删除</button>` 就是活证据：`nth` 只能靠位置、`filter` 筛不掉（文字全同）→ **唯一命名是唯一稳解，而它必须由开发给**。
8. **DOM ≠ HTML 源码**：`curl https://www.saucedemo.com/` 只拿到 1349 字节的空壳（`<div id="root"></div>`），一个输入框都没有。
   所有元素是 React 跑完才塞进 DOM 的 —— **程序读的是 DOM，不是源码**。
9. **URL 断言别用通配符**：`expect(page).to_have_url("**/inventory.html")` 实测**不匹配** `https://www.saucedemo.com/inventory.html`；
   换 `re.compile(r"/inventory\.html")` 才稳。

## 备注（今天的坑）

- **缩进退到 0 = 出了 `with` 块**：`with` **不是作用域**，块外的 `page` 变量还在，但驱动已停 → `Event loop is closed! Is Playwright already stopped?`。
  区别记住：**块外**是 Event loop closed，**块内但已 close** 是 `Target page, context or browser has been closed`。
- **`evaluate()` 里的 JS 字符串括号不配对**：Python 不报错，Playwright 把它扔进浏览器才炸 → `Error: Unexpected token ')'`，报错长得像 Python 的 traceback。多行 JS 用 `"""..."""` 写，括号靠缩进看清。
- **`.form_input` 命中 2 个**（用户名 + 密码）→ 直接 `click()` 必 strict。
- **`.error` 是状态类**：只有登录失败后才存在（`input_error form_input error`），正常态没有 → 拿它定位只在报错后找得到。
- **空车时角标不渲染**：`r.length > 0 && <span data-test="shopping-cart-badge">` → 断言写 `to_have_count(0)`，写 `to_be_visible()` 会超时红。
- **加购按钮命名规则**：`${label}-${name}` 全部小写、空格换连字符 → `add-to-cart-sauce-labs-backpack`（少写一段就静默 0 个）。

## 判据验收（重排表 #22 第 1/2 天）

| 判据 | 状态 |
|---|---|
| `02_locators.py` → 9 行命中数全对 | ✅ |
| 说出 label / placeholder / alt 为什么不落在按钮上 | ✅ |
| 亲手跑出 `strict mode violation` 并抄原文 | ✅ |
| 能解释「locator 是懒的」 | ✅ |
| `03_sauce_login.py` → `0` 然后 `1` | ✅ |
| `04_sauce_cases.py` → 三条全过 | ✅ |
| 能背出优先级：**用户能看见的 > 开发承诺的 > 样式 > 结构** | ✅ |
| 能讲清第 9 种定位（工程答案） | ✅ |
| 笔记八章 + 自检 10 题（≥7）+ 今日 3 题 | ✅ 10/10 |
| 题库 +3（Q077–Q079） | ✅ `sync_qa` 解析 75 题 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 12/02（顺延到今早补） | 断言 | 把覆盖矩阵变成一条自动断言（`coverage.csv` + `test_coverage.py`） | ✅ | 手填时把**查询参数当路径段**，造出 3 个假接口；**断言全绿也抓不到** —— 机器守规则，人守语义 |
| 12/03 | 定位 | 给 `04_sauce_cases.py` 里 6 个元素各写 2 个候选定位器 + 一句"哪个更稳" | ⬜ **12/04 早上 15 分钟做** | |

> **加练规则 12/03 定版**：**次日开工前做，不占收工时间**。
> 周一生不出题（前面没产出）→ 用独立轮换题兜底；其余日子做前一天生成的题。
> 好处：① 不吃收工时间 ② 隔一晚再看才是真复习 ③ 天然的「昨天产出 × 今天知识」串联。
> 今天早上那 15 分钟还的是 12/02 的债，正好印证这条：**移到早上，就不欠了**。

## 明天（12/04 周五）：等待策略 + 截图（半天，3 h）

**今天一直在用 `expect()` 的自动重试，明天把它讲透。**

| 内容 | 一句话 |
|---|---|
| 等待的三层 | 自动等待（默认）→ `expect()` 断言重试 → `wait_for_*` 显式等待，**顺序不能乱** |
| 为什么 `wait_for_timeout` 是最后手段 | 它不消除竞争，只把竞争窗口缩小，还让整套用例慢 3 倍 |
| 失败截图 + trace | `--tracing retain-on-failure` 能回放每一步 DOM 快照，比截图强十倍 |

**判据**：说清「`expect` 重试」和「`wait_for_timeout`」的本质区别，并跑出一个带 trace 的失败用例。
