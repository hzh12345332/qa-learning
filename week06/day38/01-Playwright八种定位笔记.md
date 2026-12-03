# Day 38 ｜ Playwright 入门：8 种定位与第 9 种

## 一、三层结构

### 1.1 browser / context / page 各是什么

| 层 | 是什么 | 什么时候用它 |
| --- | --- | --- |
| browser | 整个浏览器进程 | 全程只开一次，跑完关掉 |
| context | 一个隔离的身份：cookie、缓存、localStorage 互不干扰 | 多用户并发测试（A 登录着，B 也登录着，互不串味） |
| page | 一个标签页 | 绝大部分操作都在这里 |

### 1.2 为什么必须有 context

```text
browser
 ├── context A（standard_user 的 cookie）
 │     └── page A1, page A2   ← 两个标签页共用同一个登录态
 └── context B（locked_out_user 的 cookie）
       └── page B1            ← 和 A 完全隔离
```

- Selenium 时代要开两个浏览器窗口，慢且占内存
- Playwright 一个进程里开 N 个 context。

## 二、locator 是懒的

### 2.1 "每次操作前重新查" 与 "抓住一个元素" 的区别

- 因为单页应用（React/Vue）每次渲染都在换 DOM 节点。
- 所以"抓住一个元素" 意味着页面重新渲染后被抓住的元素可能发生变化
- "每次操作前重新查" 则是先设置好查询条件，每次要用的时候现找

### 2.2 这就是不需要 sleep 的根本原因

- "每次操作前重新查一遍"= 自动重试，这就是 Playwright 不需要写 sleep 的根本原因。

## 三、8 种定位

### 3.1 API 表

| # | API | 找什么 | 靠什么属性 |
| --- | --- | --- | --- |
| 1 | `page.get_by_role(role, name=)` | 语义角色 | `ARIA role` + 可访问名称 |
| 2 | `page.get_by_label(text)` | 表单控件 | `<label for>` / 包裹的 `label` / `aria-label` |
| 3 | `page.get_by_placeholder(text)` | 输入框 | placeholder 属性 |
| 4 | `page.get_by_text(text)` | 文本内容 | 元素的可见文本 |
| 5 | `page.get_by_alt_text(text)` | 图片 | alt 属性 |
| 6 | `page.get_by_title(text)` | 任意元素 | title 属性（鼠标悬停那个提示） |
| 7 | `page.get_by_test_id(id)` | 测试专用 | 默认 data-testid，可配置 |
| 8 | `page.locator(css_or_xpath)` | 兜底 | CSS 选择器 / XPath |

### 3.2 实测：一个按钮命中 6 种，另 3 种落在输入框/图片

**输出：**

```text
1 role         命中 1 个  标签 BUTTON
2 label        命中 1 个  标签 INPUT
3 placeholder  命中 1 个  标签 INPUT
4 text         命中 1 个  标签 BUTTON
5 alt_text     命中 1 个  标签 IMG
6 title        命中 1 个  标签 BUTTON
7 test_id      命中 1 个  标签 BUTTON
8 css          命中 1 个  标签 BUTTON
8' xpath       命中 1 个  标签 BUTTON
```

### 3.3 `get_by_label` 找不到 `<div>用户名</div>` 的实测输出（0 / 1）

**输入：**

```py
LOOKALIKE = """
<!doctype html><html lang="zh-CN"><body>
  <div class="label">用户名</div>       <!-- 视觉上像标签，其实只是个 div -->
  <input id="u1" placeholder="请输入用户名">
</body></html>
"""
page.set_content(LOOKALIKE)
print("label：", page.get_by_label("用户名").count())   # 0
print("text ：", page.get_by_text("用户名").count())    # 1
```

**输出：**

```text
label： 0
text ： 1
```

### 3.4 拿到新元素怎么判断

① 看标签 → 定 role（F12 的 Accessibility 面板读 Role + Name，别猜）

② 找「名字」→ text / label / placeholder / alt / title

③ 找「契约」→ data-testid / data-test / data-cy / data-qa

④ 最后看 id / class / 结构（状态类如 error/active 会随状态消失）

⑤ 验唯一性：document.querySelectorAll('...').length

## 四、strict mode violation

### 4.1 报错原文

```text
=== strict 报错原文 ===
Error
Locator.click: Error: strict mode violation: get_by_role("button", name="删除") resolved to 6 elements:
    1) <button>删除</button> aka get_by_role("button", name="删除").first
    2) <button>删除</button> aka get_by_role("button", name="删除").nth(1)
    3) <button>删除</button> aka get_by_role("button", name="删除").nth(2)
    4) <button>删除</button> aka get_by_role("button", name="删除").nth(3)
    5) <button>删除</button> aka get_by_role("button", name="删除").nth(4)
    6) <button>删除</button> aka get_by_role("button", name="删除").nth(5)

Call log:
  - waiting for get_by_role("button", name="删除")
```

**要点：**

① 秒报（对比：找不到会等满 30s 才 TimeoutError）

② 报错本身给了 .first/.nth 的修法

③ 6 个同名 → nth 靠位置、filter 筛不掉（文字全同）→ 唯一命名是唯一稳解 → 需要开发配合

### 4.2 三种解法对比：nth / filter / 唯一命名

| 解法 | 写法 | 什么时候用 |
| --- | --- | --- |
| .nth(i) | .nth(2) | 明确知道是第几个（顺序稳定时） |
| .filter() | .filter(has_text="张三") | 按内容筛（列表行操作） |
| 更精确的定位器 | [data-test="add-to-cart-sauce-labs-backpack"] | 永远首选：重新找唯一特征 |

### 4.3 为什么 Playwright 拒绝替你猜

- 因为替人猜会导致跑的时候全绿，以为没有问题，到了验收的时候才发现当时点的和想测的不是同一个

## 五、优先级与第 9 种

### 5.1 优先级表

| 优先级 | 方式 | 什么时候会失效 | 判断依据 |
| --- | --- | --- | --- |
| 1 | get_by_role + name | 几乎不失效（除非语义错了，那才是真 bug） | 用户/读屏软件看到的东西 |
| 2 | get_by_label | 改文案才失效 | 表单专用，和 role 同级 |
| 3 | get_by_test_id | 只有开发主动改才失效 | 明确的契约，要开发配合 |
| 4 | get_by_text | 文案一改、i18n 一上全挂 | 稳，但绑死文案 |
| 5 | get_by_alt_text / get_by_title | 元素少，语义弱 | 图片和悬停提示专用 |
| 6 | locator("#id") | id 被改成动态（id="btn-8f3a"） | 靠开发自觉 |
| 7 | locator(".class") | CSS 重构即挂 | 样式类不是标识 |
| 8 | locator("xpath") | 结构一变全挂 | 绝对 XPath 是灾难 |

### 5.2 为什么 role 排第一

- get_by_role 查的是「这个东西在语义上是不是按钮、叫什么名字」。无论前端怎么改，都不会改变"这是个按钮"。

### 5.3 saucedemo 的 data-test：set_test_id_attribute 前后 count 0 → 1

**输入：**

```py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # ① 默认配置：找 data-testid
    page = browser.new_page()
    page.goto("https://www.saucedemo.com/")
    print("== 默认 test_id（找 data-testid）==")
    print("count:", page.get_by_test_id("login-button").count())   # 0

    # ② 改配置：这个站点的测试属性叫 data-test
    #    配置类的东西在开页面前定好，别依赖"后面设也能生效"
    p.selectors.set_test_id_attribute("data-test")
    page2 = browser.new_page()
    page2.goto("https://www.saucedemo.com/")
    print("== 改成 data-test 之后 ==")
    print("count:", page2.get_by_test_id("login-button").count())  # 1

    browser.close()
```

**输出：**

```text
== 默认 test_id（找 data-testid）==
count: 0
== 改成 data-test 之后 ==
count: 1
```

### 5.4 第 9 种定位：跟开发商量加 test-id

- 如果页面上一没有 role、二没有 label、三没有 test-id，class 是随机哈希，那么去跟写这个页面的开发说：「这个按钮能不能加个 data-test="submit-order"？这样 QA 的自动化不会因为你们改样式就挂。」
- 定位不稳的时候，我不会用 XPath 硬扛。我会先看有没有 role/label 可用； 如果这是个动态页面、class 全是哈希，我会提需求让开发加 data-test 属性 —— saucedemo 这种教学站都自带 data-test，说明这在业界是标配做法。

### 5.5 元素字典

| 元素 | 推荐定位 | 为什么 |
| --- | --- | --- |
| 用户名输入框 | get_by_placeholder("Username") 或 get_by_label("Username") | 两种都行：它有 placeholder="Username"，也有 aria-label="Username" |
| 密码输入框 | get_by_placeholder("Password") 或 get_by_label("Password") | 同上 |
| 登录按钮 | get_by_role("button", name="Login") | `<input type="submit" value="Login">`，隐式 role = button，可访问名 = value |
| 错误提示 | get_by_role("alert") | `<h3 role="alert" data-test="error">` —— 有 alert 角色，不用碰 data-test |
| 购物车链接 | get_by_role("button", name="Cart, empty") | `<a role="button" aria-label="Cart, …">`，作者写全了 |
| 商品列表容器 | page.locator('[data-test="inventory-list"]') | 无语义容器 |
| 单个商品卡片 | page.locator('[data-test="inventory-item"]') | 6 个，需 .nth() 或 .filter() |
| 加购按钮（背包含） | page.locator('[data-test="add-to-cart-sauce-labs-backpack"]') | 唯一，不用撞 strict |
| 购物车角标 | page.locator('[data-test="shopping-cart-badge"]') | 空车时不渲染 → to_have_count(0) |

**得到这张表的技巧：**

①：`curl https://www.saucedemo.com/` 拿到首页 HTML

②：找到 `<script src="/assets/index-xxxx.js">` 下载

③：先把首页里那个 JS 文件的地址找出来：

```bash
curl -s https://www.saucedemo.com/ | grep -o '/assets/index-[^"]*\.js'
```

④：下载那个 `.js`

⑤：搜 data-test= 出现的地方，一次看全所有测试钩子

### 5.6 三条用例跑通（B3 判据）

| 用例 | 考的技术点 |
| --- | --- |
| 1 | to_have_url + to_have_count(6) |
| 2 | get_by_role("alert") —— 错误横幅有 alert 角色，不用碰 data-test |
| 3 | add-to-cart-sauce-labs-backpack 唯一命名，天然避开 strict |

**输出：**

```text
用例 1 ✅ 通过
用例 2 ✅ 通过
用例 3 ✅ 通过
```

### 5.7 坑：URL 断言用通配符不可靠

- `expect(page).to_have_url("**/inventory.html")`   # ❌ 实测不匹配 `https://www.saucedemo.com/inventory.html`

- `expect(page).to_have_url(re.compile(r"/inventory\.html"))`   # ✅ 正则无歧义

## 六、自检 10 题

| # | 问题 | 能答出来吗 |
| --- | --- | --- |
| 1 | Playwright 的 locator 什么时候才真正去 DOM 里找元素？为什么这样设计 | 在用的时候才去找，这样设计可以预防因为页面重新渲染导致的报错 |
| 2 | browser / context / page 各管什么？测试两个不同用户为什么要两个 context | browser 管的是总进程，context 管的是隔离的身份，page 管的是一个标签页。因为一个 context 代表一种身份，两个用户不同所以要两个 context。 |
| 3 | 8 种定位列全，并说出哪两种天生不属于按钮 | `page.get_by_role(role, name=)`，`page.get_by_label(text)`，`page.get_by_placeholder(text)`，`page.get_by_text(text)`，`page.get_by_alt_text(text)`，`page.get_by_title(text)`，`page.get_by_test_id(id)`，`page.locator(css_or_xpath)`。`page.get_by_label(text)`，`page.get_by_placeholder(text)`和`page.get_by_alt_text(text)`天生不属于按钮 |
| 4 | 为什么 get_by_role 排第一？前端重构后它会不会挂 | 因为它不应该随着前端重构而改变。不会 |
| 5 | get_by_label("用户名") 为什么找不到 `<div>用户名</div>`？它只认哪三样东西 | 因为 `<div>用户名</div>` 只是在视觉上是标签，在语义上什么都不是。它只认 `<label for=...>`，包裹住控件的  `<label>` 和 `aria-label` 三样东西 |
| 6 | get_by_test_id() 默认找哪个属性？saucedemo 用它为什么失败，怎么修 | 默认找一个可配置的属性名，默认叫 data-testid。因为 saucedemo已经为测试准备好了钩子 `data-test`，加一条`p.selectors.set_test_id_attribute("data-test")` |
| 7 | strict mode violation 是什么？三种解法各自适用什么场景 | strict mode violation 是：定位命中多个元素时，Playwright 直接报错、不替你猜第一个。它保护你「点的就是你想测的那个」。三种解法：`.nth(i)` 靠位置（顺序变了就点错）`.filter(has_text=)` 按内容筛（内容全同时失效） 唯一命名 [data-test=...]（永远首选） |
| 8 | expect(locator).to_be_visible() 和 locator.is_visible() 有什么区别 | expect 是“我要求它可见，等到可见为止”；is_visible() 是“我看一眼，现在可见吗”。 拿 is_visible() 写断言 = 自己把自己写成了永远绿灯的假断言。 |
| 9 | 什么叫"第 9 种定位"？为什么说它是工程答案而不是技术答案 | 希望开发加个 data-test="submit-order"。因为这一步不是技术问题，是协作问题，所以是工程答案而不是技术答案 |
| 10 | saucedemo 购物车空车时角标怎么断言？为什么不能写 to_be_visible() | 应该使用`expect(badge).to_have_count(0)`进行断言。因为空车时那个 span 根本不渲染，使用`expect(badge).to_be_visible()` 会导致超时报红（它在等一个永远不会出现的元素） |

**expect(locator).to_be_visible() vs locator.is_visible()：**

| 区别 | expect(...).to_be_visible() | locator.is_visible() |
| --- | --- | --- |
| 会不会等 | 会重试（默认 5 秒） | 不等，立即返回 True/False |
| 失败时 | 抛 AssertionError，测试红 | 不抛错，只返回 False |
| 用在哪 | 断言 | 判断/分支（if loc.is_visible(): ...） |

## 七、还没搞懂的

- 无

## 八、今日 3 题

- Q077 | Playwright 的 locator 和 Selenium 的 find_element 在"什么时候找元素"上有什么区别 | Selenium 先取节点存着（重渲染就失效），Playwright 只存查询条件、用时现查 → 所以不用 sleep | ✅ | §2.1
- Q078 | 6 个同名按钮直接 click 会怎样，三种解法哪种优先 | 报 strict mode violation；nth（靠位置）< filter（靠内容）< 唯一命名（首选） | ✅ | §4.2
- Q079 | 同事让你用 XPath 硬扛哈希 class，你怎么回答 | 不硬扛，提需求让开发加 data-test —— 这是协作问题不是技术问题 | ✅ | §5.4

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交
