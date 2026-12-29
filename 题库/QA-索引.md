# 题库索引（唯一复习入口）

> **复习只看这个文件。**
> 完整答案在笔记里，「展开」列只放**指针** —— **绝不在这里抄答案**。

## 用法

- 每次复习只扫「状态」列，**跳过 ✅**
- 🔁 / ⬜ 的题，按「展开」去翻笔记 → **合上笔记，用一句话讲出来**
- 讲得出来 → 改 ✅；卡住 → 留 🔁
- 连续三次 ✅ → 移到文末「归档区」，不再复习

## 状态说明

| 标记 | 含义 |
|---|---|
| ⬜ | 未掌握 |
| 🔁 | 要复习（讲得出来但会卡） |
| ✅ | 已掌握（不看笔记能讲清） |
| 📦 | 已归档（连续三次 ✅） |

## 索引

| ID | 问题 | 一句话答案 | 展开 | 状态 |
|---|---|---|---|---|
| Q001 | `COUNT(条件)` 为什么算错 | 布尔值永远 0/1，不为 NULL | day13/错题清单 | ✅ |
| Q002 | Cookie 和 Session 的区别 | Cookie 是索引，Session 是内容 | day16 §2.1 | ✅ |
| Q003 | JWT 为什么不能立即撤销 | 服务端不存任何东西 | day16 §3.4 | 🔁 |
| Q004 | refresh token 治哪个代价 | 只治前两个，且只是压缩窗口 | day16 §3.4 | 🔁 |
| Q005 | 无状态的缺点是什么 | 不是"会被抓"，是"没法止血" | day16 §3.4 | 🔁 |
| Q006 | `-D` 会改变请求方法吗 | 不会，它只打印响应头 | day16 §1.3 | ✅ |
| Q007 | 状态码 200 能证明业务成功吗 | 不能，只证明服务器回话了 | day15 §Q5 | ✅ |
| Q008 | httpbin 的 /bearer 为什么任意 token 都 200 | 它只校验格式不校验值，是"假鉴权" | day17 | ⬜ |
| Q009 | 怎么测出"只验格式不验身份"的接口 | 拿一个无效但格式合法的 token 去请求 | day17 | ⬜ |
| Q010 | Basic Auth 的 401 是因为密码错吗 | 不是，是类型不匹配（端点要 Bearer） | day17 | ⬜ |
| Q011 | `pm.response.json()` 在 401 响应上报 JSONError 是为什么 | 失败响应的 body 可能不是 JSON，解析会抛异常 | day17 | ⬜ |
| Q012 | 断言"响应里不能有 X"该怎么写 | 用 `pm.response.text()` 做子串检查，别用 `json()` | day17 | ⬜ |
| Q013 | `pm.response.json().data.token` 报 undefined 是为什么 | 这个接口根本不返回 token，字段不存在 | day17 | ⬜ |
| Q014 | 断言该怎么确定字段路径 | 先看响应 Body 的实际 JSON，再按结构写 | day17 | ⬜ |
| Q015 | `.not.be.empty` 遇到 undefined 为什么报错 | 要先 `.to.be.a('string')` 再 `.not.empty` | day17 | ⬜ |
| Q016 | 为什么 401 的响应 body 是空的 | 安全上不泄露失败原因，框架默认只给状态码 | day17 | ⬜ |
| Q017 | `pm.response.json()` 报 JSONError 怎么排查 | 先看 Response Size 里 Body 是不是 0，再看 Content-Type | day17 | ⬜ |
| Q018 | `jsonSchema` 报错 "should be number" 是什么意思 | 说的是 schema 要求，不是实际类型；实际值要自己看响应体 | day18 §1.2 | 🔁 |
| Q019 | 怎么让断言报错带上实际值 | 用 `pm.expect(实际值).to.be.a('类型')`，别用 schema | day18 §1.2 | 🔁 |
| Q020 | URL 栏里写了 GET 会报什么错 | Invalid protocol，因为 Postman 把 "GET " 当成了协议 | day18 | ✅ |
| Q021 | 脚本加的头为什么在 Headers 标签页看不到 | Headers 是静态配置，Console 才是实际发出的 | day18 | ✅ |
| Q022 | 怎么验证脚本真的改了请求 | 看 Console 的 Request Headers，或换 /get 让服务器回显 | day18 | 🔁 |
| Q023 | pip install 报 "No matching distribution (from versions: none)" 怎么排查 | 先确认 pip 与 python 是否同一环境（改用 python -m pip），再换镜像源 | day19 | 🔁 |
| Q024 | 题 A（SQL）为什么错 | 先定主表再贴表，聚合里不能塞子查询，分组要带主键 | day19 §九 | 🔁 |
| Q025 | 为什么装了根证书就能改 HTTPS 流量？ | 因为证书校验的信任链终点是“人手动信任的根”，装上就等于授权了一个中间人。 | day20 | 🔁 |
| Q026 | Android 7 以后 App 为什么抓不到包 | App 只信系统证书，用户装的 CA 不在信任链里 | day20 | 🔁 |
| Q027 | 抓包只看到 Tunnel 说明什么 | 只转发未解密，证书或解密开关没生效 | day20 §3.3 | 🔁 |
| Q028 | 集合变量和环境变量谁优先？ | 环境优先。 我在 Github API 环境下跑 HTTPBin 集合，{{baseUrl}} 被解析成 api.github.com，/status/500 在 GitHub 上不存在 → 404 而不是 500。 | day21 | 🔁 |
| Q029 | 为什么 06 必须排在 05 后面 | 06需要用到05存的集合变量`uid` | day21 §3.5 | ✅ |
| Q030 | 怎么证明别人也能跑我的集合 | 不配置环境，导入直接跑一遍，结果全绿 | day21 §2.6 | ✅ |
| Q031 | 接口和 URL 的区别是什么 | URL 是地址，接口是约定（方法 + 参数 + 响应结构 + 状态码语义）；一条请求只是接口的一次调用 | day22 | 🔁 |
| Q032 | `os.path.join` 会检查或创建文件吗 | 不会，它只拼字符串；真正创建文件的是 open | day23 | 🔁 |
| Q033 | `def` 定义时函数体会执行吗 | 不会，只有被调用时才执行；形参在调用时才有值 | day23 | 🔁 |
| Q034 | 改了 indent，为什么 `back == d` 还是 True | indent 只改格式不改数据，== 比的是数据 | day23 | 🔁 |
| Q035 | 类属性和实例属性什么时候用哪个 | 可变对象放 `__init__`，只读常量放类体 | day24 | 🔁 |
| Q036 | `if __name__ == "__main__"` 解决什么问题 | 让文件既能直接运行又能被 import | day24 | 🔁 |
| Q037 | 继承和组合怎么选 | is-a 用继承，has-a 用属性 | day24 | 🔁 |
| Q038 | 什么是闭包，闭包存在的三个条件 | 内层函数 + 引用外层变量 + 外层返回内层函数 | day25 | 🔁 |
| Q039 | `@timer` 到底做了什么 | 等价于 run_case = timer(run_case)，原函数被 wrapper 包住 | day25 | 🔁 |
| Q040 | 为什么装饰器要加 @functools.wraps | 保住 `__name__` 和 `__doc__`，否则 pytest 用例名全变成 wrapper | day25 | 🔁 |
| Q041 | 带参数的装饰器为什么要多一层 | 外层收参数返回装饰器，@retry(3) 等价于 retry(3)(f) | day26 | 🔁 |
| Q042 | @retry 怎么保证最后一次失败仍抛出 | 最后一次不再重试，直接 raise 原异常 | day26 | 🔁 |
| Q043 | 哪些接口不能加重试 | 非幂等接口（POST 下单、扣款），重试会重复副作用 | day26 | 🔁 |
| Q044 | 可迭代对象和迭代器的区别 | 有 `__iter__` 是可迭代对象，再有 `__next__` 才是迭代器 | day27 | 🔁 |
| Q045 | yield 和 return 的区别 | return 结束函数返回一次，yield 暂停函数可多次产出 | day27 | 🔁 |
| Q046 | 生成器为什么省内存 | 惰性求值，每次 next 才产一个，不构造整个序列 | day27 | 🔁 |
| Q047 | `with` 背后的两个方法 | `__enter__` 进入返回资源，`__exit__` 退出（正常/异常都调） | day28 | 🔁 |
| Q048 | `@contextmanager` 怎么实现的 | 用生成器：yield 之前是 enter，之后是 exit，要 try/finally | day28 | 🔁 |
| Q049 | 为什么用 logging 不用 print | 能分级、能按级别关、能同时写文件、自带时间和来源 | day28 | 🔁 |
| Q050 | pytest 怎么知道哪些函数是测试 | 文件 `test_*.py` 或 `*_test.py`；函数以 `test` 开头（惯例 `test_`）；类 `Test` 开头且没有 `__init__` | day29 | 🔁 |
| Q051 | pytest 的 assert 为什么比 unittest 的 assertXxx 好用 | 一个裸 assert 通吃所有比较，不用记 30 个方法名；断言重写让失败时打印中间值 | day29 | 🔁 |
| Q052 | pytest 退出码 5 是什么意思，为什么不能当成功 | 没收集到任何用例；测试根本没跑，比失败更该报错 | day29 | 🔁 |
| Q053 | fixture 和普通函数的区别 | 用例写参数名声明需求，pytest 找同名 fixture 先执行再把返回值注入参数，不用显式调用 | day30 | 🔁 |
| Q054 | yield 版 fixture 的清理何时执行 | 用例结束后；scope 决定时机（module 在模块末、session 在整轮末），多个 fixture 逆序收尾 | day30 | 🔁 |
| Q055 | 什么情况不能把 fixture 设成 session 作用域 | 有状态或会被用例修改的东西；共享会串味，导致单跑绿、一起跑红 | day30 | 🔁 |
| Q056 | conftest.py 是干什么的，为什么不用 import | pytest 自动加载的配置/夹具文件，放 fixture；同目录及子目录的测试自动可用，靠目录树加载而不是 import | day31 | 🔁 |
| Q057 | 多个 conftest.py 的 fixture 谁覆盖谁 | 就近优先（子目录覆盖父目录）；fixture 只向下生效，父目录用不了子目录的 | day31 | 🔁 |
| Q058 | conftest.py 出错会怎样 | 加载期报 ImportError，退出码 4，整轮一条测试都跑不起来 | day31 | 🔁 |
| Q059 | parametrize 的三个要素 | 参数名字符串（"a,b"）+ 数据组列表（每组一个元组）+ 函数签名同名收参数 | day32 | 🔁 |
| Q060 | ids 是干什么的，不写会怎样 | 自定义用例名让失败定位更清楚；不写就自动用参数值拼成 [1-200] | day32 | 🔁 |
| Q061 | parametrize 传空列表会怎样，为什么危险 | 每条都 SKIPPED（got empty parameter set），不是通过；数据读空时 CI 会误判为绿 | day32 | 🔁 |
| Q062 | 为什么 pytest 版不用 try/except 包住每条用例 | 每条用例独立运行，异常不中断其余；吞掉异常会丢 traceback | day33 | 🔁 |
| Q063 | summary() 和 sys.exit() 各被什么替代了 | 前者被 pytest 结尾行，后者被 pytest 退出码 0/1/5 | day33 | 🔁 |
| Q064 | 钩子里的 row 是什么作用，换个参数名会怎样 | 注入触发器，测试函数签名必须同名；换个名就是收集期 ERROR fixture not found | day33 | 🔁 |
| Q065 | pytest.ini 里 addopts / testpaths / pythonpath 各解决什么问题 | 默认参数 / 默认路径 / 模块搜索路径 | day34 | 🔁 |
| Q066 | --env 从命令行传到 fixture 要几步 | addoption 注册 → config.getoption 读 → fixture 拼配置文件名 | day34 | 🔁 |
| Q067 | 失败快照怎么实现的，两个钩子各管什么 | Session.hooks.response 记请求 + pytest_runtest_makereport 失败时塞进 rep.sections | day34 | 🔁 |
| Q068 | 接口自动化框架为什么要分出 api/ 和 utils/ 两层 | utils 管怎么发（client/超时/hook），api 管发什么（路径/参数名/鉴权格式），用例只管期望什么 | day35 | 🔁 |
| Q069 | --env + config/*.json 解决什么问题 | 换环境不改代码，URL 只出现一处；choices 让错拼报退出码 4 而不是 1 | day35 | 🔁 |
| Q070 | 用 session 级 fixture 拿 token 有什么代价 | 省重复登录，但 token 会过期、前置失败会让整批用例一起挂 | day35 | 🔁 |
| Q071 | 测试用例的输入空间分哪五类，为什么每类至少一条 | 正常/边界/非法/缺参/无权限；每类对应一种独立失败原因，缺一类就有一类 bug 永远发现不了 | day36 | 🔁 |
| Q072 | parametrize 的三要素和 ids 的作用 | 参数名 + 数据列表 + ids；ids 让报告里的用例名回答「这是什么情况」而不是「数据长什么样」 | day36 | 🔁 |
| Q073 | 为什么边界值必须先实测再写断言 | 文档没写清、直觉常错（limit=0 实测返回全部 194 条）；按直觉写就是写一条必然挂的用例 | day36 | 🔁 |
| Q074 | Allure 的三个零件各是什么，缺一个会怎样 | JDK 跑 CLI / allure-commandline 渲 HTML / allure-pytest 写 JSON；缺插件时 --alluredir 不报错但目录为空 | day37 | 🔁 |
| Q075 | allure serve 和 allure generate 的区别，M2 要哪个 | serve 起临时服务看，关掉就没；generate 产静态目录可交付。M2 要 generate | day37 | 🔁 |
| Q076 | M2 的三条命令是哪三条，各自失败说明什么 | pip install -r / pytest --alluredir / allure generate；分别对应依赖、环境、CLI 三层问题 | day37 | 🔁 |
| Q077 | Playwright 的 locator 和 Selenium 的 find_element 在"什么时候找元素"上有什么区别 | Selenium 先取节点存着（重渲染就失效），Playwright 只存查询条件、用时现查 → 所以不用 sleep | day38 §2.1 | ✅ |
| Q078 | 6 个同名按钮直接 click 会怎样，三种解法哪种优先 | 报 strict mode violation；nth（靠位置）< filter（靠内容）< 唯一命名（首选） | day38 §4.2 | ✅ |
| Q079 | 同事让你用 XPath 硬扛哈希 class，你怎么回答 | 不硬扛，提需求让开发加 data-test —— 这是协作问题不是技术问题 | day38 §5.4 | ✅ |
| Q080 | Playwright 的自动等待在 click() 之前会检查哪五项？其中哪一项是 Selenium 时代"点了没反应/点偏"的主要来源？ | 检查 `Visible`，`Stable`，`Receives Events`，`Enabled`，`Editable`。其中 `Stable` 是Selenium 时代"点了没反应/点偏"的主要来源 | day39 §1.2 | ✅ |
| Q081 | wait_for_timeout(3000) 和 expect(...).to_have_count(6) 等的分别是什么？为什么前者在 CI 上尤其不可靠？ | wait_for_timeout(3000)等的是时间，expect(...).to_have_count(6)等的是条件。CI 机器更慢、还要跑并发，你猜的秒数在 CI 上会被打破；expect 等条件，慢多少只是多等一会儿，不会假失败。 | day39 | 🔁 |
| Q082 | 线上 CI 报了一条 TimeoutError，本地重跑通过。你要做的第一件事是什么？trace 能帮你回答哪些截图回答不了的问题？ | 第一件事是**定性** —— 放大 timeout 重跑 / 看 trace / 重跑 3–5 次，判断属于「假失败 · flaky · 真缺陷 · 用例写错」哪一类，**而不是先去改代码或加大 retries**。查看 trace。trace 可以答"为什么会变成这样" | day39 | 🔁 |
| Q083 | data-test="open-menu" 为什么点不动？你会改成什么？ | 有测试属性的不一定是能接收事件的。我会改成`#react-burger-menu-btn` | day41 §4.1 | ✅ |
| Q084 | force=True 能让用例"过"，为什么反而是坑？ | 用例需要的不是"过"，而是指出错在哪。而 force=True 把错误吞了或是误报。 | day41 §4.2 | ✅ |
| Q085 | Page 类里该不该写 expect(...)？为什么？ | 不应该写。因为 Page 类应该放"我能做什么"，而不是"我要什么"。同一个动作可以有不同的期望 | day41 §3 | ✅ |
| Q086 | 锁定用户的错误断言，为什么用 to_contain_text 而不是 to_have_text？片段为什么不能短成 locked out？ | to_have_text 是整句比对，前缀/标点一变就挂；to_contain_text 是包含关系，只验业务片段，稳定。片段也不能太短：locked out 会被 unlocked 误匹配。 | day42 | 🔁 |
| Q087 | 共用 context 时，为什么挂的是 test_04 和 test_remove？为什么总耗时从 5.5s 涨到 33.5s？ | 因为这两个都需要一个没加购的环境，共用 context 时它们用的是 test_03 已经加购的所以挂。因为找不到需要的元素，所以多了 30s 超时等待 | day42 | ✅ |
| Q088 | 什么条件下"必须"把登录抽成 fixture？今天为什么不抽？ | 有 teardown（清数据 / 登出）、需要参数化（多账号 / 多数据）、在 3 个以上文件里重复，这三种条件下必须抽。今天不需要清数据，也不用参数化，文件也仅有 2 个。 | day42 | 🔁 |
| Q089 | 2 passed, 1 rerun 和 1 failed, 2 rerun 分别说明什么？看到 R 你该做什么？ | 2 passed, 1 rerun 说明一次重试后 2 条用例通过； 1 failed, 2 rerun 说明经过两次重试之后还是失败。看到 R 应该判断用例失败是用例错误还是网络波动 | day43 | ✅ |
| Q090 | 失败 3 次只留下 1 张截图，问题出在哪？怎么修？ | 失败多次产生的截图都是一个名字，同一个名字图片会被最后的一张替换。可以让失败产生的截图用用例名字+时间戳做图片名。 | day43 | ✅ |
| Q091 | 新 context 隔离了三样东西，但它不解决什么问题？该补哪两法？ | 新 context 隔离了cookie / localStorage / 缓存。不能解决服务端创建的数据。应该补数据前缀和 teardown 清理 | day43 | ✅ |
| Q092 | 为什么 GUI 模式不能用来压测？同一份脚本，两种模式的数字差在哪？ | GUI 需要渲染，会拖慢压测。两种模式的数字差在压测机自己 | day44 | ✅ |
| Q093 | summary = 100 in 00:00:02 = 54.0/s 里，54 是怎么算的？为什么先看 TPS 而不是 Avg？ | 54 是TPS = 请求数 ÷ 精确活跃时长（首请求开始 → 末请求结束），不是 ÷ 显示出来的那个 2 秒。Avg 是平均耗时，主要影响的是用户体验。TPS 是吞吐量，主要影响的是能否正常使用 | day44 | 🔁 |
| Q094 | 0 in 00:00:00 = /s 且 Err: 0，说明压测成功还是根本没跑？怎么判断？ | 说明压测根本没跑。可以看 `0 in 00:00:00`。`0 in 00:00:00` 说明脚本跑了，但一个请求都没发出去 | day44 | ✅ |
| Q095 | Err: 0.00% 能证明什么、不能证明什么？Assertion error: false 和 responseCode: 500 的区别是什么？ | Err: 0.00% 能证明状态码是 200，不能证明功能可用。Assertion error: false：服务器正常，但内容不对。responseCode: 500：服务器出问题了 | day45 | ✅ |
| Q096 | 怎么证明 CSV 真的生效了？（说出至少两条证据） | URL各打 50 次，状态码一半 200 一半 404，Err: 50 | day45 | ✅ |
| Q097 | 90% Line 和 Average 有什么区别？为什么报告里两个都要有？ | 90% Line 指的是有 90% 的请求比这个快，Average 指的是平均值。因为平均响应时间可以看出来程序是否符合预期，90% Line 可以看出来用户使用体验。 | day45 | 🔁 |
| Q098 | 为什么「平均响应时间」不能单独用来下性能结论？举一个你自己遇到的例子 | day45的3条CSV就是例子，有一条超时就会大幅增加平均响应时间。Avg 会被少数慢请求拉高，所以要用分位数（p50/p90/p99）+ TPS 一起看：TPS 说容量，分位数说体验。今天 100 线程 TPS 只涨 1%，但 p99 涨了 3.7 倍——只看 TPS 就漏了这个。 | day46 | ✅ |
| Q099 | p90 和 p99 分别适合回答什么问题？什么时候必须看 p99？ | p90 适合回答大多数用户的情况，p99 适合回答极少数用户的情况。在意极限的时候必须看 p99。 | day46 | ✅ |
| Q100 | 加线程以后 TPS 不再上涨，你怎么判断瓶颈在压测机还是被测系统？ | 看 p50 的变化，加线程后 p50 明显涨就是服务器瓶颈，基本不动就是压测机瓶颈。 | day46 | ✅ |
| Q101 | 性能报告的结论段必须包含哪三样东西？各举一个反例 | 必须包含：①一个数字。②一个边界。③一个动作。反例：①性能良好。②服务器吞吐量有 1880。③可以上线 | day47 | ✅ |
| Q102 | 为什么报告里必须写「测试条件」？不写会导致什么后果？ | 因为需要告诉看报告的人是在什么条件下跑出来的结果。不写会导致别人没办法复现结果。不写条件，数字不可比（换环境就不能对比）。也不可用作决策依据。 | day47 | ✅ |
| Q103 | TPS 达到 1880 但 p99 是 868ms，你怎么判断能不能上线？ | 先问目标 TPS 和 SLA（p99 阈值）——1880 是否达标、868ms 是否超 SLA；再评估 1% 慢请求对业务的影响。p90 只有 10ms 不代表没问题，因为问题恰恰藏在 p99 里。 | day47 | ✅ |
| Q104 | Locust 的 wait_time 不设会怎样？为什么要设成 constant(0)？ | 不设置会有默认有1-2秒等待时间，会导致TPS偏离较多。因为设成 constant(0) 可以让每个虚拟用户不等待，立刻发下一个请求。 | day48 | ✅ |
| Q105 | JMeter 的 p50 在 Locust 的 CSV 里叫什么？Requests/s 对应什么？ | 叫`Median Response Time`，Requests/s 对应`TPS` | day48 | ✅ |
| Q106 | 换成 Locust 之后，为什么 TPS 还是 1880 左右？ | 因为换工具不会改变环境属性。瓶颈是环境的属性，不是工具的属性 | day48 | ✅ |
| Q107 | 镜像和容器是什么关系？docker stop 和 docker rm 差在哪？ | 镜像是模板、容器是实例；实例创建后就绑死那个镜像 ID。stop = 停止容器：进程停了、端口释放，但容器和可写层还在（docker ps -a 看得见）；rm = 连容器带可写层删掉 | day49 | 🔁 |
| Q108 | Dockerfile 的 EXPOSE 8000 和 docker run -p 8081:8000 分别做什么？少一个会怎样？ | Dockerfile 的 EXPOSE 8000 是声明我监听 8000 端口，docker run -p 8081:8000 是把宿主机的 8081 接进来。少 -p → 访问不到；少 EXPOSE → 不影响。 | day49 | 🔁 |
| Q109 | 为什么数据库数据不能直接放在容器里？数据卷怎么解决？ | 直接放在容器里会出现因为容器被删或者被重建而丢失数据。数据卷是生命周期是独立于容器的。 | day49 | ✅ |
| Q110 | Dockerfile 里为什么 COPY requirements.txt . 要放在 RUN pip install 前面？COPY . . 放前面会怎样？ | 把依赖和项目分开，进行逐层缓存。放在前面会导致代码变化，COPY . . 之后的层都会重跑（RUN pip install 也重跑）；前面的 FROM、WORKDIR 还是 CACHED | day50 | ✅ |
| Q111 | compose 文件里 `proxy_pass http://app:8000` 的 app 是什么？depends_on 能保证 nginx 一定拿到 200 吗？ | app 指的是compose 里的服务名，服务名 = 同一网络里的 DNS 名。不能保证，depends_on 只负责先开，如果开完之后有延迟 depends_on 保证不了能返回 200 | day50 | 🔁 |
| Q112 | docker compose up -d --build 和 docker compose down 分别做了什么？down 不删什么？ | `docker compose up -d --build` 先 build 再起，`docker compose down` 先停再删容器最后删网络。不删镜像和数据卷。 | day50 | ✅ |
| Q113 | Jenkins 服务 active、8080 也在监听，但浏览器打不开 —— 可能是什么原因？怎么解决（至少两种办法）？ | 访问路径：阿里云安全组没开 8080，所以 Windows 浏览器访问 `http://公网IP:8080`不通。两种办法：① SSH 隧道 ssh -N -L 8080:127.0.0.1:8080 qa + 浏览器 `http://localhost:8080`（推荐）；② 阿里云控制台开安全组 8080（不推荐长期暴露）。 | day51 | ✅ |
| Q114 | ssh -N -L 8080:127.0.0.1:8080 qa 里两个 8080 分别是谁的端口？-N 是什么？ | 前面的是本地端口，后面的是目标端口。-N是不执行远程命令 | day51 | ✅ |
| Q115 | Freestyle 和 Pipeline 的区别？为什么 Pipeline 的配置能进 Git？ | Freestyle 的配置是在 UI 界面点，Pipeline 的配置是写在代码里。因为 Pipeline 的配置是写在代码里，可以放进文件被上传到 Git | day51 | ✅ |
| Q116 | 为什么 usermod -aG docker jenkins 之后必须 systemctl restart jenkins 才生效？ | usermod 改的是用户组数据库，现在的 jenkins 还在拿着旧的用户组运行，重启才可以使用新用户组。 | day52 | ✅ |
| Q117 | Pipeline script from SCM 里 Jenkins 怎么拿到 week06/project1/Jenkinsfile？workspace 里为什么已经有整个仓库？ | 把 project1 上传到 Git之后，再在 Script Path 设置地址。因为 Jenkins 先 clone 仓库、再读 Jenkinsfile | day52 | ✅ |
| Q118 | Jenkinsfile 里为什么需要 dir('week06/project1') { ... }？不写会在哪个目录跑？ | 因为 `docker build ... .` 的 `.` 是当前目录 —— 不 dir 的话 . 是 workspace 根，根目录没有 Dockerfile → build 失败。不写会跑在 `/var/lib/jenkins/workspace/day52-project1` | day52 | 🔁 |
| Q119 | Build periodically 和 Poll SCM 的触发条件差在哪？各自触发的构建，Console Output 第一行分别显示什么？ | Build periodically 是到时间触发，Poll SCM 是每隔一段时间检测一次 Git，Git 有变化就会触发。Build periodically Console 第一行是 `Started by timer`；Poll SCM 第一行显示 `Started by an SCM change` | day53 | 🔁 |
| Q120 | Jenkinsfile 里声明 parameters { string(name: 'PYTEST_ARGS', ...) } 后，传 -m smoke 是怎么变成 pytest 命令行参数的？定时 / 轮询触发的构建用的是哪个值？ | Jenkins 跑构建时把参数值注入成环境变量 PYTEST_ARGS，shell 在运行时展开 $PYTEST_ARGS。用的是 `defaultValue` | day53 | ✅ |
| Q121 | 为什么 docker run 要加 `-v ...` 和 `--user "$(id -u):$(id -g)"`？junit 步骤为什么放 `post { always { ... } }`？ | 因为文件不能随着容器销毁而消失，`-v` 是绑定挂载（bind mount）到宿主机目录；`--user` 是让容器内进程以 `uid:gid 116:122`（jenkins 的数字 id）跑 → 写出的文件属 jenkins（容器里没有叫 jenkins 的用户也生效）放 `post { always { ... } }` 是为了失败也能有报告产出 | day53 | ✅ |
| Q122 | 企业微信群机器人为什么给一个 webhook URL 就能发消息？为什么这个 URL 不能写进 Jenkinsfile（要放 Jenkins 凭据）？ | URL 里的 key 标识哪个群机器人，往这个 URL POST JSON，企业微信就以该机器人身份往群里发消息——不需要登录，URL 本身就是口令；写进公开仓库的 Jenkinsfile = 谁都能拿它发消息 | day54 | 🔁 |
| Q123 | 通知为什么要放在 post { always { ... } } 里？currentBuild.currentResult 和 withEnv 在通知流程里各起什么作用？ | 因为放在 stage 里面会因为前面的 stage 失败导致没有执行，但是失败时的通知也很重要，所以放在 post { always { ... } } 里确保任何情况都会执行。currentBuild.currentResult 是本次构建的结果（SUCCESS / FAILURE / UNSTABLE / ABORTED）；withEnv 把它注入成环境变量 BUILD_RESULT，notify.py 才能读到。 | day54 | 🔁 |
| Q124 | GitHub Actions 的 workflow 放哪、谁执行、怎么触发？它和 Jenkins 的三个区别是什么？ | workflow 放仓库根 .github/workflows/，GitHub 执行，有 push 到 main 且改了这些路径才触发。区别：①机器：GitHub Actions 是 GitHub 的 runner，Jenkins 是云服务器。②配置：GitHub Actions 是 .github/workflows/*.yml，Jenkins 是 Jenkinsfile +  job 页面配置。③触发：GitHub Actions 是push 到 main 且路径匹配触发和`pull_request / schedule / workflow_dispatch`触发，Jenkins 是手动/定时/Poll SCM 触发。 | day54 | 🔁 |
| Q125 | 项目 3 的三类数据源分别是什么？合规红线是哪几条？ | 1. 公开接口文档。2. 自己的业务。3. 公开需求数据集。红线：不抓取需要登录的平台数据；不涉及真实的公司名称、业务信息和代码；数据源必须全部脱敏或公开；引用公开内容用自己的话改写，留下来源 + 许可 | day55 | 🔁 |
| Q126 | 需求描述为什么要有唯一的 req_id 和 scenario_tags？后面哪些指标 / 环节会用到它们？ | req_id 是每条需求的唯一标识 → 生成的每条用例写 req_id 关联回需求（追溯）；每条需求的有效率、覆盖率按 req_id 汇总。scenario_tags 定义这条需求的场景清单 → 场景覆盖率 的分母（需求场景总数）从这里来；漏测率也按场景算。 | day55 | 🔁 |
| Q127 | 为什么样本要覆盖「简单 CRUD / 中等业务流 / 复杂状态机」三种复杂度？只准备一种会怎样？ | 三种复杂度对 AI 难度不同（简单 CRUD 容易、复杂状态机、权限、并发弱）；只准备一种 → 结论以偏概全，提效比、漏测数字无法推广，也没法对比不同复杂度下 AI 的表现差异 | day55 | ✅ |
| Q128 | 数据清洗要清洗哪些东西？为什么 scenario_tags 要写成「具体场景」而不是「异常 / 边界」这类类别词？ | 数据清洗要洗：完整性、脱敏复查、复杂度复核、待验证、来源/许可。类别词太宽泛，没办法判断用例是否覆盖，并且类别词在不同需求间还会混。 | day56 | 🔁 |
| Q129 | 第 7 章的 4 个评分维度是哪 4 个？你们保留哪 3 个、权重怎么分？为什么砍掉那个？ | 有效性、可执行性、覆盖贡献、缺陷发现潜力。我保留了有效性、可执行性、覆盖贡献，权重为 40%、30%、30%。因为缺陷发现潜力太过主观，难用规则进行自动评价。 | day56 | 🔁 |
| Q130 | 「有效性」为什么权重最高？总分怎么算、怎么判「可直接采用 / 修改后采用 / 弃用」？ | 因为「捏造功能是最大的浪费」。每个维度得分 × 该维度权重，最后相加。≥ 3.5 可直接采用；2.0 ≤ 总分 < 3.5 修改后采用；< 2.0 弃用；有效性 = 0（凭空捏造）→ 直接「弃用」，不看总分 | day56 | ✅ |
| Q131 | scorer.py 怎么用规则判断「有效性 = 0（捏造）」？为什么只查接口路径不够？ | scorer.py 判有效性 = 0 两条路：① 用例带了路径但路径不在需求 text → 0（捏造）；② 没提路径时，用例正文汉字 2 字词跟需求文本一个都对不上 → 0（疑似捏造）。细节词（「」词 + 数字 + 渠道词）只管 4 vs 5，不管 0 | day57 | 🔁 |
| Q132 | 「可执行性」的 0 / 1–2 / 3–4 / 5 分在规则里各看什么特征？「预期只有方向」和「前置含糊」各给几分？ | 看三要素：没步骤 / 没预期，或步骤里没有动作动词 0；缺前置 + 预期模糊 1；缺前置但预期清晰 2；前置明确，预期模糊 3；前置和预期都清晰，但步骤模糊 4；三要素齐全、步骤可照做、预期明确可判定 5。「预期只有方向」给 3 分；「前置含糊」给 2 分。 | day57 | 🔁 |
| Q133 | 判定的顺序是什么？为什么必须「先查重命中 → 一票否决 → 总分阈值 → 覆盖贡献封顶」？覆盖贡献 ≤2 封顶解决什么问题？ | 先查重命中 → 一票否决 → 总分阈值 → 覆盖贡献封顶。因为查重命中的优先级最高，一票否决次之，假设一个用例同时满足多个条件，最后的判定结果应该来自优先级最高的，所以判定的顺序应该和优先级顺序一致。解决了「同场景、无新边界/异常 → 覆盖贡献 1–2，但有效性/可执行性都高 → 总分仍 ≥3.5」的换皮用例，例如：CASE-B-004：3.7 本可直接采用 → 封顶修改后采用，没有封顶可能会出现同一场景只是说法不同，却都判定可直接采用。 | day57 | ✅ |
| Q134 | 拆分后为什么 from rules import WEIGHTS 能直接导入？rules.py 和 data/requirements.jsonl 各放什么（新增一条需求要改代码吗）？ | Python 会把脚本所在目录（src/）加进 sys.path。rules.py 放词表 / 阈值 / 权重，data/requirements.jsonl 放需求描述集。不用改代码，写在 data/requirements.md 后运行 scripts\build_dataset.py 即可 | day58 | ✅ |
| Q135 | prompts/v1.md 为什么用 <<REQ_ID>> 占位而不是 str.format？parser.py 比 json.loads 多了哪几步？ | 用 str.format 占位会出现把 { }当占位符导致报错。多了去围栏、找数组、校验字段。 | day58 | 🔁 |
| Q136 | 批量跑的「已有用例」是哪来的？为什么 results.jsonl 每条要带 prompt_version？有效率 / 覆盖率怎么算？ | 同一需求、按生成顺序排在前面的、已打分的用例。可以清楚的知道根据什么模板得到的数据。有效率 = (可直接采用 + 修改后采用) ÷ 生成数；覆盖率 = 生成用例用到过的 scenario_tags 去重数 ÷ 该需求 scenario_tags 总数。 | day58 | ✅ |
| Q137 | 基线组除了「耗时」还要记什么？为什么 3 轮要轮换需求顺序、每轮重写，还要给人跟 AI 同一份 scenario_tags？ | 除了耗时还要记场景标签、覆盖到的场景集合、每需求条数 N、同一套规则打分（同一把尺）。因为需要让每条需求被放在「第一 / 中间 / 最后」的机会均等，每轮重写 = 3 次独立重复（防复制，否则方差是假的）。因为要控制变量，让人和 AI 拿到的是同一份输入。 | day59 | 🔁 |
| Q138 | 10 对标注上 2-gram 的最佳阈值 0.40 得到 TP=1、FP=0、FN=1：为什么既不能直接改 0.85，也不能说「0.40 比 0.85 好」？FP / FN 各是什么代价？ | 因为一旦修改了阈值，之前基于 0.85 得出的结果就需要全量重算 + 与旧结果不可比。因为 0.4 是基于这 10 对标注来的最佳阈值，换一批样本可能就变了，影响预览 40 对 2→11、无标签不知多少误杀，B-001↔B-002 分数倒挂 → 特征问题不是阈值问题。FP 会导致把好用例误杀，FN 会导致换皮重复漏网。 | day59 | 🔁 |
| Q139 | 一轮里「parser 拒收 5 条」和「scorer 判弃用 3 条」有什么区别？这两种情况在有效率、拒收率、覆盖率里分别怎么处理？为什么有效率的分母不是 5？ | 拒收 = parser 阶段没产出合法用例 → 不进有效率分母、进拒收率（拒收 ÷ 请求数）；弃用 = 解析成功后被规则判的 → 进分母不进分子；覆盖率：弃用 / 查重命中的也计入覆盖，拒收不计（该轮该需求成功 0 条 → 覆盖率记 0）；「判弃用说明生成时不符合标准」说法不对——判弃用是规则评分结论（查重命中 / 一票否决 / 总分 <2 等） | day59 | 🔁 |
| Q140 | 只报 AI 在 A-001 最高一轮 100% 覆盖率、只报纯生成最高一轮 267×，两个都是「挑最好看的数」。分别藏掉了什么？正确口径是什么（3 轮均值 ± 样本标准差 / 端对端含复核）？ | 只报 100% 会藏掉方差（另两轮 55.6 → 70.4 ± 25.7pp）；只报 267× 藏掉的是**“纯生成”口径本身不含复核**（三轮纯生成 267.0/202.0/124.4）→ 端到端 2.32× ± 0.21，复核占 97.9–99.2%。正确的口径应该是报均值 ± 样本标准差：70.4% ± 25.7pp，提效比报端对端(分母含人工审核时间) | day60 | 🔁 |
| Q141 | AI 每轮覆盖率 80.2% 高于人工 59.3%，但漏测率是 7.7%（AI 漏 2/26）不是负的。这两个指标矛盾吗？分子分母 / 比较对象分别是什么？漏的是哪两个场景？ | 不矛盾，因为覆盖率看的是生成了多少含有需求里场景的用例，漏测率看的是并集差 ÷ 人工并集。覆盖率：分子是没被拒收的生成用例包含的场景，分母是这个需求的总场景的数量；漏测率：分子是人工并集有且 AI 并集无，分母是人工并集 26。比较对象：覆盖率是用例和需求比；漏测率是 AI 和人工比。漏的是"主播取消直播"、"通知被关闭"两个场景 | day60 | 🔁 |
| Q142 | 规则 vs 人工一致率 60%（27/45）怎么拆？A 类 8 条和 B 类 10 条各是什么、规则各错在哪个方向？为什么不能只说「规则不准」、为什么今天不直接改 rules？ | 拆成 A"被误杀(事实可用，被判弃用)"和 B"被放过(修改后采用，被判直接可用)"两种。A类全部在 REQ-C-001，规则错在：ACTION_RE 没收录「导出 / 生成」等动词，步骤使用了这些词被判executable=0 一票否决。B类 7 条补了需求没写的 403 / 400 / 409 等细节，规则没有错，问题是 4.6 仍 ≥3.5 → 可直接采用，是判据尺度的问题。只有3 条 validity=5 是因为步骤不具体/预期少断言。因为两个方向改法完全不同，不能笼统的说「规则不准」。因为一旦改规则，之前的结果就需要全量重算 + 与旧结果不可比。 | day60 | 🔁 |

## 归档区（连续三次 ✅，不再复习）

| ID | 问题 | 归档日期 |
| --- | --- | --- |
| Q001 | `COUNT(条件)` 为什么算错 | 2026-11-29 |
| Q002 | Cookie 和 Session 的区别 | 2026-11-29 |
| Q006 | `-D` 会改变请求方法吗 | 2026-11-29 |
| Q007 | 状态码 200 能证明业务成功吗 | 2026-11-29 |
| Q020 | URL 栏里写了 GET 会报什么错 | 2026-11-29 |
| Q021 | 脚本加的头为什么在 Headers 标签页看不到 | 2026-11-29 |
