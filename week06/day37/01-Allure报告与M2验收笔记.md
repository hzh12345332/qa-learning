# Day 37 ｜ 项目 1 收尾：Allure 报告 + README

## 一、Allure 的三个零件

### 1.1 数据流（pytest → JSON → HTML）

```text
pytest 跑用例
   │  ← 零件② allure-pytest（pytest 插件，跑的时候写 JSON）
   ▼
reports/allure-results/*.json        ← 原始数据，丑，没人看
   │  ← 零件③ allure-commandline（Java 程序，把 JSON 变成 HTML）
   ▼
reports/allure-report/index.html     ← 人看的
```

### 1.2 三个零件各干什么，缺了会怎样（贴表）

| # | 零件 | 干什么 | 缺了的症状 |
| --- | --- | --- | --- |
| ① | JDK | 运行 allure 这个 Java 程序 | Error: JAVA_HOME is not set，或者启动直接报 UnsupportedClassVersionError |
| ② | allure-pytest | pytest 插件：跑用例时把结果写成 JSON | --alluredir 不报错，但目录是空的 ← 最坑 |
| ③ | allure-commandline | allure 命令：JSON → HTML | allure: command not found |

### 1.3 前置检查三条命令的实测输出

**① 有 Java 吗：**

```bash
java -version
```

**输出：**

```text
java version "1.8.0_131"
Java(TM) SE Runtime Environment (build 1.8.0_131-b11)
Java HotSpot(TM) 64-Bit Server VM (build 25.131-b11, mixed mode)
```

**③ CLI 装了吗：**

```bash
allure --version
```

**输出：**

```text
2.46.2
```

**② 插件装了吗：**

```bash
python -m pip show allure-pytest
```

**输出：**

```text
Name: allure-pytest
Version: 2.16.2
Summary: Allure pytest integration
Home-page: https://allurereport.org/
Author: Qameta Software Inc., Stanislav Seliverstov
Author-email: sseliverstov@qameta.io
License: Apache-2.0
Location: D:\Python312\Lib\site-packages
Requires: allure-python-commons, pytest
Required-by:
```

### 1.4 装 CLI：PATH 写进 ~/.bashrc；为什么不能用 setx PATH

- setx 会把 PATH 截断到 1024 个字符，Windows 的 PATH 一般早就超过这个长度
- 用 ~/.bashrc，或者 GUI 里「环境变量」对话框。

## 二、serve 和 generate

### 2.1 对比表

| 对比 | `allure serve <results>` | `allure generate <results> -o <out>` |
| --- | --- | --- |
| 干什么 | 起一个本地 HTTP 服务，临时渲染 | 生成一个目录（静态 HTML） |
| 产物 | 在系统临时目录，关掉就没了 | `<out>/index.html`，文件留着 |
| 适合 | 自己开发时看 | 给别人 / 交给 CI / 存档 |
| 结束方式 | Ctrl+C | 自动结束 |

### 2.2 为什么 --alluredir 不写进 addopts

- addopts 的意思是「每次跑都附加」
- 意味着单条调试也会产生报告，污染正式报告
- 配置项放"每次都要的东西"，一次性参数放命令行。

### 2.3 run_all.sh 加了什么（贴 diff）

```sh
# 出两份可以拿走的报告
for env in test prod; do
    allure generate reports/allure-$env -o reports/report-$env --clean
done

exit $fail
```

## 三、装饰器

### 3.1 feature / story / title / severity

- `@allure.feature("鉴权")` ：模块级分组（报告里的大分类）
- `@allure.story("登录失败")` ：场景级分组（feature 下的子类）
- `@allure.title("密码错误 → 400 + Invalid credentials")` ：人话标题（替换函数名）
- `@allure.severity(allure.severity_level.NORMAL)` ：严重级别

### 3.2 step 的用法（贴一个包了业务动作的例子）

**输入：**

```py
@allure.step("登录并取回 token")
def login(self, username, password):
    return self.client.post("/auth/login",
                            json={"username": username, "password": password})

@allure.step("获取当前登录用户信息")
def me(self, token=None):
    headers = {"Authorization": "Bearer " + token} if token else {}
    return self.client.get("/auth/me", headers=headers)
```

**输出：**

```text
在 Allure Report 中的用例页可以看到测试步骤
```

### 3.3 title 和 parametrize 怎么配合

- parametrize 会把 [wrong-password] 拼在标题后面
- 标题说"是什么事"，方括号说"哪组数据"

## 四、附件（把请求快照挂进报告）

### 4.1 conftest 改了什么（贴代码）

**修改后的代码：**

```py
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.failed:
        trace = getattr(item, "_trace", None)
        if trace is not None:
            snapshot = "\n".join(trace) or "（这次没发出请求）"
            rep.sections.append(("请求快照", snapshot))
            allure.attach(                        # ← 新增：同时挂进报告
                snapshot,
                name="请求快照",
                attachment_type=allure.attachment_type.TEXT,
            )
```

### 4.2 报告里的附件长什么样（贴内容）

```text
POST https://dummyjson.com/auth/login -> 200
```

### 4.3 为什么这比"终端里能看到"值钱

- 因为不打开终端、不重跑、不猜。

## 五、M2 验收

### 5.1 三条命令 + 前置条件

**三条命令：**

```bash
pip install -r requirements.txt                                  # ① 装依赖
python -m pytest --alluredir=reports/allure-results              # ② 跑用例
allure generate reports/allure-results -o reports/allure-report --clean   # ③ 出报告
```

**前置条件：**

```text
新机器要装 JDK 和 allure-commandline。
```

### 5.2 project1 自带 pytest.ini 的决定与理由

| 方案 | 做法 | 好处 | 代价 |
| --- | --- | --- | --- |
| A. 只用 repo 根那份（现状） | 什么都不做 | 一处维护 | 只拷 project1/ 出去跑不了（testpaths/pythonpath 丢了） |
| B. project1/ 自带一份 | 新建 week06/project1/pytest.ini | 真·自包含，cd project1 && pytest 直接能跑 | 两处 addopts 要同步 |

### 5.3 模拟新机器的 5 步（贴输出）

```text
【为什么要做这一步】
M2 原话：「项目 1 能在新机器上 3 条命令跑起来，出 Allure 报告。」
在开发机（工作区）里验不算 —— 那里什么都是热的：包已装、报告目录已存在、
PATH 已配好。必须 git clone 到干净目录，才能暴露"漏提交"和"只在我机器上能跑"。

【关键前提】git clone 只克隆已提交的内容 → 必须先 commit 再 clone，
否则测的是半个项目，M2 会「假通过」。
```

**5 步命令：**

```bash
mkdir -p /d/tmp/newmachine && cd /d/tmp/newmachine   # ① 干净目录
git clone /d/work/qa-learning repo                    # ② 模拟别人拿到仓库
cd repo/week06/project1                               # ③ 进项目目录
pip install -r requirements.txt                       # ④ 装依赖
python -m pytest --alluredir=reports/allure-results   # ⑤ 跑用例
allure generate reports/allure-results \
       -o reports/allure-report --clean               # ⑥ 出报告
```

**实测输出（2026-12-02 晚，AI 代跑；commit f984a4d）：**

- 前 3 步—clone 之后关键文件都在：

```text
week06/project1/requirements.txt          有
week06/project1/pytest.ini                有
week06/project1/README.md                 有
week06/project1/data/login.csv            有     ← CSV 真的进了仓库
week06/project1/testcases/test_products.py 有
```

- 第 ④ 步——三个包版本精确匹配（AI 侧用 --no-index 代替联网；真·新机器上会显示下载过程）：

```text
Requirement already satisfied: requests==2.34.2 ...
Requirement already satisfied: pytest==9.2.0 ...
Requirement already satisfied: allure-pytest==2.16.2 ...
```

- 第 ⑤ 步：

```text
..................                                                       [100%]
18 passed in 31.40s
结果文件数: 67
```

- 第 ⑥ 步：

```text
Report successfully generated to reports\allure-report
index.html 存在: yes
报告大小: 2.2M
```

**结论：**

| M2 的三个考点 | 实测 | 结论 |
| --- | --- | --- |
| 新机器（clone 出来的干净副本） | 5 个关键文件都在 | ✅ |
| 3 条命令 | ④⑤⑥ 逐条成功，没有第四条 | ✅ |
| 出 Allure 报告 | index.html 存在、2.2 MB | ✅ |

> （2026-12-05 更新）本段是 12/02 用 `--no-index`（走本地缓存/全局已装）的记录，**保留原样不改**；
> 12/05 已用 venv 空环境 + 真联网复跑通过，见 `week06/day40/README.md`。

### 5.4 README 六段（贴目录/结构）

**六段各回答一个问题：**

| # | 段 | 回答谁的问题 |
| --- | --- | --- |
| 1 | 这是什么 | 这是测什么的？我为什么要看下去 |
| 2 | 前置条件 | 我怎么确认环境装好了 |
| 3 | 三条命令 | 每条跑完应该看到什么？失败说明什么 |
| 4 | 报告在哪 | 怎么打开？打不开怎么办 |
| 5 | 目录分层 | 我想改 X，该动哪几个文件 |
| 6 | 已知限制 | 什么情况会误报？我怎么判断 |

**目录结构：**

```text
week06/project1/
├── README.md                 91 行 —— 六段
├── pytest.ini                 6 行 —— testpaths=testcases / pythonpath=.
├── requirements.txt           3 行 —— requests / pytest / allure-pytest
├── run_all.sh                    —— 串跑 test+prod，出两份报告
├── conftest.py                  —— --env / cfg / trace / client / 失败快照
├── api/
│   ├── auth_api.py              —— login / me（都挂 @allure.step）
│   └── product_api.py           —— detail / list / search
├── utils/
│   ├── api_client.py            —— 拼 URL + 默认超时 + 复用 Session
│   └── asserts.py               —— 三层断言 5 个函数
├── config/
│   ├── test.json                —— baseUrl + timeout 10
│   └── prod.json                —— baseUrl + timeout 30
├── data/
│   └── login.csv                —— 4 行负向登录数据
├── testcases/
│   ├── conftest.py              —— auth_token（session 级）
│   ├── test_smoke.py            —— 3 条
│   ├── test_products.py         —— 9 条
│   ├── test_auth_negative.py    —— 2 条
│   ├── test_login_data.py       —— 4 条（CSV 驱动）
│   └── t_snap.py                —— 故意失败演示（不收集）
└── report/
    └── .gitkeep                 —— 空壳（产物在 repo 根 reports/）
```

**分层表：**

| 目录 | 放什么 | 谁读它 |
| --- | --- | --- |
| config/ | 环境配置（baseUrl / timeout） | conftest.py 的 cfg fixture |
| utils/ | 与业务无关的工具：断言、请求封装 | api/ 和用例都 import |
| api/ | 接口对象层：一个模块一个类，只拼路径和参数 | 用例调它 |
| data/ | 用例数据（CSV） | parametrize 读 |
| testcases/ | 用例 + conftest.py | pytest 收集 |
| report/ | 空壳占位（产物实际在 repo 根 reports/） | — |

**改一个东西动几个文件：**

| 想改的东西 | 动几个文件 | 动哪些 |
| --- | --- | --- |
| 换测试环境（域名） | 1 | config/test.json |
| 改接口路径 | 1 | api/product_api.py |
| 加一条用例（数据不同） | 0 | 只往 data/login.csv 加一行 |
| 加一条用例（逻辑不同） | 1 | testcases/ 新增一个函数 |
| 改期望（400 → 422） | 0（数据驱动那 4 条） | data/login.csv |
| 加重试 / 换超时 | 1 | utils/api_client.py |

## 六、自检 10 题

| # | 问题 | 一句话回答 |
| --- | --- | --- |
| 1 | Allure 的三个零件各是什么，缺哪个会让「--alluredir 不报错但目录是空的」 | 三个零件是：JDK / allure-pytest / allure-commandline。**缺 allure-pytest 时**，`pytest --alluredir=<任意目录>` 不报错，但目录是空的。 |
| 2 | allure serve 和 allure generate 的区别，M2 要的是哪个 | allure serve 是起一个本地 HTTP 服务。allure generate 是生成一个目录（静态 HTML）。M2要一份能拿走的文件，所以要的是 allure generate |
| 3 | 为什么 --alluredir 不该写进 pytest.ini 的 addopts | addopts 的意思是「每次跑都附加」。但是单条调试这种也会生成报告，最后污染正式报告 |
| 4 | allure generate 的 --clean 省了会出什么鬼故事 | 会出现 我明明删了用例，报告里还有。这个事故 |
| 5 | @allure.title 和函数名，报告里显示哪个 | 报告里显示 @allure.title |
| 6 | @allure.step 包在什么东西上才有意义 | 包在「业务动作」上 |
| 7 | 请求快照进报告靠哪个函数，改在哪 | `pytest_runtest_makereport` 里，`rep.sections.append(...)` 之后加 `allure.attach(...)` |
| 8 | M2 的「3 条命令」具体是哪三条，各自失败说明什么 | ① `pip install -r requirements.txt` —— 失败 = 依赖没锁或镜像不通 ② `pytest --alluredir=...` —— 失败 = 插件没装或环境不对 ③ `allure generate ...` —— 失败 = CLI 没装或 Java 版本不够 |
| 9 | 为什么「新机器」验证必须先提交再 clone | 因为git clone 只克隆已提交的内容。 |
| 10 | project1/pytest.ini 里的 testpaths 为什么不带 week06/project1/ 前缀 | 相对这份 ini 所在的目录（project1/），所以不带 week06/project1/ 前缀 |

## 七、还没搞懂的

- 无

## 八、今日 3 题

- Q074 | Allure 的三个零件各是什么，缺一个会怎样 | JDK 跑 CLI / allure-commandline 渲 HTML / allure-pytest 写 JSON；缺插件时 --alluredir 不报错但目录为空 | 🔁
- Q075 | allure serve 和 allure generate 的区别，M2 要哪个 | serve 起临时服务看，关掉就没；generate 产静态目录可交付。M2 要 generate | 🔁
- Q076 | M2 的三条命令是哪三条，各自失败说明什么 | pip install -r / pytest --alluredir / allure generate；分别对应依赖、环境、CLI 三层问题 | 🔁

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交
