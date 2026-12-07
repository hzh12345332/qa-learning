# Day 41 ｜ Page Object 分层

> 日期：2026-12-07（周一）｜ 任务 #23 第 1/3 天
> 产出：`week07/project2/`（config / base / pages / tests）

## 第1章 今天改掉了什么

**原来 `04_sauce_cases.py` 的写法：** 

```py
def login(page, username, password):
    page.goto(BASE)
    page.get_by_placeholder("Username").fill(username)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()


def case3(page):
    login(page, "standard_user", "secret_sauce")
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator('[data-test="shopping-cart-badge"]')).to_have_text("1")
```

**现在的写法：**

```py
def test_login_ok(page):
    LoginPage(page).open().login(*STANDARD)

    expect(page).to_have_url(re.compile(r"/inventory\.html"))
    expect(InventoryPage(page).items()).to_have_count(6)
```

## 第2章 Page Object 三句话

1. 按页面区分出类
2. 类只负责两件事：元素怎么找、能够做什么
3. 测试只负责调用，不能把类的功能往里塞

### 2.1 分层图

```text
week07/project2/
├── config/
│   └── settings.py          # 环境配置：BASE_URL / TIMEOUT_MS（不放账号）
├── base/
│   └── base_page.py         # 通用动作：goto / loc / click / fill / text_of
├── pages/
│   ├── login_page.py        # 登录页：open / login / error_text
│   ├── inventory_page.py    # 商品页：加购 / 角标 / 开菜单 / 登出
│   └── cart_page.py         # 购物车：商品名 / 数量 / 去结算
├── tests/
│   └── test_smoke.py        # 2 条：登录成功 + 加购到购物车
├── conftest.py              # browser / page 两个 fixture
└── pytest.ini               # testpaths + pythonpath
```

- 判据：改这个值是在换「运行环境」还是换「测试场景」？
     换环境 → settings；换场景 → 用例（用语义化常量，不用 USER1/USER2）

### 2.2 和 project 1 的对比

| 层 | 项目 1（已有） | 项目 2（今天要建） | 共同特征 |
| --- | --- | --- | --- |
| 通用能力 | utils/api_client.py → ApiClient | base/base_page.py → BasePage | 换个系统还能用 |
| 业务封装 | api/auth_api.py → AuthApi<br>api/product_api.py → ProductApi | pages/login_page.py → LoginPage<br>pages/inventory_page.py → InventoryPage | 换个页面就得改 |
| 用例 | testcases/ | tests/ | 只写意图 + 期望值 |
| 配置 | config/ | config/ | 同一个 |

### 2.3 如何判断 BasePage 到底放哪些动作

| # | 问题 | 答"否/有"就不进 |
| --- | --- | --- |
| 1 | 换一个网站（taobao、jd）这个方法还用得上吗？ | 用不上 → 是业务，不进 |
| 2 | 方法名里有业务词吗（login / cart / product / order）？ | 有 → 不进 |
| 3 | 它是在操作浏览器，还是在表达业务？ | 表达业务 → 不进 |

## 第3章 为什么 expect 不放进 Page 类

- expect 属于期望，应该归于测试。
- Page 只说"我能做什么"（加购、登出），不说"应该怎样"（角标应该是 1）
- 例如：同样一个点加购按钮这个动作，在不同的页面的期望也可能不同。如果 expect 放进 Page 类就写死了。

## 第4章 实测踩到的四个坑

### 4.1 data-test 挂在 img 上

- 证据：`[data-test="open-menu"]` 的 tagName = IMG，父元素是 DIV；真正的按钮是 `#react-burger-menu-btn`（BUTTON）
- 报错：`TimeoutError ... <button id="react-burger-menu-btn"> intercepts pointer events`
- 结论：**data-test 存在 ≠ 能点**；定位器要找"能接收事件的元素"，不是"有测试属性的元素"

### 4.2 force=True

- 证据 1：force=True 点 [data-test="open-menu"]（img）能"点开" —— 坐标正好压在 button 上，是假成功
- 证据 2：force=True 点菜单里的 logout 报 Element is outside of the viewport（x = -276，在视口外）
- 报错：`Error: Locator.click: Element is outside of the viewport...attempting click action / scrolling into view if needed / done scrolling`
- 结论：click(force=True) 会绕过拦截，跳过全部可操作性检查，掩盖真实问题

### 4.3 to_be_visible ≠ 在视口内

- 证据：`bounding_box: {'x': -276, 'y': 184, 'width': 252, 'height': 41}`
- 报错：无
- 结论：`visible` 只看"有没有尺寸、是不是 display:none"，不管坐标在哪。

### 4.4 item_names() 返回的是列表，不是 locator

- **当时的错误写法**（已改成 `return self.loc(...)`）：

- `cart_page.py` 的  L12-16：

```py
def item_names(self):
    return self.page.locator(self.ITEM_NAME).all_inner_texts()   # ← 返回 list
```

- 其中的 `all_inner_texts()` 是立刻取值，然后返回内容是 `["Sauce Labs Backpack"]` 的列表

- 在测试中：

```py
expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])
```

- 测试中的 `to_have_text` 是 Locator 专属的断言，它要的是「元素」，不是「已经取出来的值」。但是 `cart_page.py` 的  L12-16给的是列表，所以 `actual` 的值是对的，错的是类型。

**两种断言的边界：**

```py
# ✅ 值断言：立即比，失败就失败，不会等
assert cart.item_names() == ["Sauce Labs Backpack"]

# ✅ 元素断言：会自动重试到超时（页面慢也能过）
expect(cart.item_names()).to_have_text(["Sauce Labs Backpack"])
```

- 规则：Page 的方法返回 locator（能配 expect，自动重试）；
     返回 list/str 就只能配 assert（立即比，不重试）。
     —— 选哪种，取决于测试要不要"等"。

## 第5章 「改一处」验证记录

| 改什么 | 结果 | git diff 行数 |
|---|---|---|
| `[data-test="username"]` → `#user-name` | 2 passed | 1 |
| → `#user-name-TYPO` | 失败，报错含 TYPO | 1 |

- 改完确认：git diff 只有 1 个文件 1 行，tests/ 目录零改动。

## 第6章 今日 3 题

- Q083 | data-test="open-menu" 为什么点不动？你会改成什么？ | 有测试属性的不一定是能接收事件的。我会改成`#react-burger-menu-btn` | ✅ | §4.1 |
- Q084 | force=True 能让用例"过"，为什么反而是坑？ | 用例需要的不是"过"，而是指出错在哪。而 force=True 把错误吞了或是误报。 | ✅ | §4.2 |
- Q085 | Page 类里该不该写 expect(...)？为什么？ | 不应该写。因为 Page 类应该放"我能做什么"，而不是"我要什么"。同一个动作可以有不同的期望 | ✅ | §3 |

## 九、今日问答（AI 提问）

> 2026-12-07（Day 41）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. `force=True` 点 open-menu 能"点开"、点 logout 却报 outside viewport，同一个参数为什么两种结果？**

答：一种恰好碰上位置重叠，另一种没碰上；说明 force 的成功不取决于元素状态，靠碰运气。
判：✅ 对。force 跳过可操作性检查、直接按坐标点，成败取决于坐标落在谁身上、在不在视口内。

**Q2. `item_names()` 返回 list 时，还能写 `expect(...).to_have_text(...)` 吗？该改成什么？**

答：不能；改成 `assert cart.item_names() == "Sauce Labs Backpack"`。
判：❌ 前半对、后半**类型写错**：返回值是 `["Sauce Labs Backpack"]`（列表），写成 `== "..."`（字符串）永远不等。正确是 `== ["Sauce Labs Backpack"]`。§4.4 刚写「错的是类型」，这题又犯了同一个错。

**Q3. `locked_out_user` 写进 settings 还是用例？常量怎么命名？**

答：用例里，属于场景；命名 `LOCKED`。
判：✅ 对。判据：换环境 → settings；换场景 → 用例。语义化命名，不用 `USER2`。

**Q4. 页面慢 2 秒时，`assert` 和 `expect` 哪个会失败？**

答：assert 失败、expect 通过（assert 立即比，expect 自动重试）；超过 5 秒两种都挂，要加长 expect 超时。
判：✅ 对。补充：本项目 `conftest.py` 已把 expect 超时设成 **15s**，5s 是 Playwright 默认值。

**Q5. 改完 `login_page.py` 后 2 passed，但 `git diff` 显示 3 个文件，说明什么？**

答：不知道。
判：❌ 说明「改一处」没守住——一个定位器改动只该动 1 个文件。去 `git diff --stat` 看另外两个：含 `tests/` → 测试里还藏着定位器（§3.10 判据破了）；是不相关改动 → 两件事混进一个 commit。

**小结**：3 对 2 错。Q2 = 知道结论但没盯住类型；Q5 = 正向会、反向不会 —— 与 12/06 复盘同一模式（认知到位、执行没跟上）。

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交
