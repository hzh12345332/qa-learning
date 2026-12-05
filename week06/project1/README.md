# 项目 1 ｜ DummyJSON 接口自动化测试框架

## 一、这是什么

- 测 DummyJSON 的接口自动化框架
- 六层分层
- 19 条用例
- 被测系统地址：`https://dummyjson.com`
- 为什么这么分层：六层 = 配置/工具/接口/数据/用例/产物

## 二、前置条件

| 依赖 | 装法 | 怎么确认 |
| --- | --- | --- |
| JDK 8+ | 已装即可 | `java -version` → `1.8` 或更高 |
| allure-commandline 2.46.2 | 下载 zip → 解压 → `bin/` 加进 PATH | `allure --version` → `2.46.2` |
| Python 3.12 | 已装即可 | `python --version` → `3.12.x` |

- 注意别用 setx PATH 加 PATH —— 会截断到 1024 字符，python/git 全没了，用 ~/.bashrc 或 GUI

## 三、三条命令

> 以下命令都在 `week06/project1/` 目录下执行（`requirements.txt` 在这里）。

**① 装依赖：**

```bash
pip install -r requirements.txt    # ① 装依赖
```

**② 跑用例：**

```bash
python -m pytest --alluredir=reports/allure-results     # ② 跑用例
```

**期望输出：**

```text
19 passed in 28.37s
```

- 如果不是`19` 说明有用例漏了，需要检查用例脚本

**③ 出报告：**

```bash
allure generate reports/allure-results -o reports/allure-report --clean   # ③ 出报告
```

**期望输出：**

```text
Report successfully generated to reports\allure-report
```

- 报错 `command not found` = allure CLI 没装好

## 四、报告在哪

- 报告放在 `reports/allure-report/index.html`
- 可以使用 `allure open reports/allure-report` 进行查看

## 五、目录分层

| 目录 | 放什么 | 谁读它 |
| --- | --- | --- |
| config/ | 环境配置（baseUrl / timeout） | conftest.py 的 cfg fixture |
| utils/ | 跟业务无关的工具：断言、请求封装 | api/ 和用例都要 import |
| api/ | 接口对象层：一个模块一个类，只拼路径和参数 | 用例调它 |
| data/ | 用例数据（CSV / JSON） | parametrize 读 |
| testcases/ | 用例 + conftest.py | pytest 收集 |
| report/ | 空壳占位（产物实际在 repo 根的 `reports/`） | — |

**改一个东西动几个文件：**

| 想改的东西 | 要动几个文件 | 动哪些 |
| --- | --- | --- |
| 换测试环境（域名） | 1 | config/test.json |
| 改接口路径（/products → /v2/products） | 1 | api/product_api.py |
| 加一条用例（数据不同） | 0 | 只往 data/login.csv 加一行 |
| 加一条用例（逻辑不同） | 1 | testcases/ 新增一个函数 |
| 改期望（400 → 422） | 0（数据驱动那 4 条） | data/login.csv |
| 加重试 / 换超时 | 1 | utils/api_client.py |

## 六、已知限制

1. 只是公开 demo，并非真实场景。无权限只有一种情况，真实场景还有其他三种情况
2. limit=0 行为是实测的
3. 数据可能变。数据改变会导致用例莫名报错。
4. 用例依赖公网 API，网络抖动会导致偶发失败。跑失败先重跑一次；连续失败才是真问题。

### 实测数据（2026-12-05 稳定性验证）

- 本机连跑 5 轮 95 条次全过；助手独立跑 5 轮时 1 次失败（`test_product_detail[id=0]`，`requests.exceptions.*`），单条重跑 3 次全过。
- 判定：**环境型 flaky（公网依赖），非用例缺陷**。12/02 也有一次（`test_product_not_found`，同类异常）。
- 注意：95 条次 0 失败在 1% 故障率下也有约 38% 概率发生 → **全绿不能证明「不受网络影响」**。
- 复现：`for i in 1 2 3 4 5; do python -m pytest -q 2>&1 | tail -1; done`
