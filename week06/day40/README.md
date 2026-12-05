# Day 40 ｜ 缓冲 / 补漏日：结清三笔账

## 一、M2 真·新机器自跑

### 1.1 使用 `venv` 制造一台"新机器"

```bash
# ① 干净目录（不要放在仓库里面）
rm -rf /d/tmp/newmachine2
mkdir -p /d/tmp/newmachine2
cd /d/tmp/newmachine2
```

```bash
# ② 造"新机器"
python -m venv venv
```

```bash
# ③ 进去（Git Bash 里用 source）
source venv/Scripts/activate
```

### 1.2 验证

**输入：**

```bash
python -V
```

**期望输出：**

```text
Python 3.12.10
```

**实际输出：**

```text
Python 3.12.10
```

**输入：**

```bash
pip list
```

**期望输出：**

```text
Package Version
------- -------
pip     25.0.1
```

**实际输出：**

```text
Package Version
------- -------
pip     25.0.1
```

- 证明已经进入 `venv` 中。Python 3.12 起 venv 不再带 setuptools，只有 pip 才是空环境

### 1.3 M2 的真实三步

#### 前置条件

```bash
# ④ clone（真·照文档走）
ssh -T git@github.com
git clone git@github.com:hzh12345332/qa-learning.git
cd qa-learning/week06/project1
```

#### 第 1 条命令：`pip install -r requirements.txt`

环境：**空 venv**（`pip list` 初始只有 `pip` 一个包）+ 真联网。

```text
Successfully installed allure-pytest-2.16.2 allure-python-commons-2.16.2 attrs-26.1.0
certifi-2026.11.20 charset_normalizer-3.5.3 colorama-0.4.6 idna-3.21 iniconfig-2.3.1
packaging-26.4 pluggy-1.7.0 pygments-2.21.0 pytest-9.2.0 requests-2.34.2 urllib3-2.8.0
```

**两个可验证的点**：

1. requirements.txt 只有 **3 行**，装出 **14 个包** → 依赖树自动解析
2. `allure-python-commons` **不在** requirements.txt 里，被 `allure-pytest` 自动拉下来 → 不需要手写传递依赖

（联网证据：`Downloading ...whl` 的行在下面附上）

```text
Collecting pytest==9.2.0 (from -r requirements.txt (line 2))
  Downloading https://pypi.tuna.tsinghua.edu.cn/packages/51/39/1f5d8c8877a0fa327db959c19341d4be61660de1ab6b7391f9eb805bcd67/pytest-9.2.0-py3-none-any.whl (411 kB)
Collecting allure-pytest==2.16.2 (from -r requirements.txt (line 3))
  Downloading https://pypi.tuna.tsinghua.edu.cn/packages/ba/57/29f41ee6f00e4d860f260b10d4672ffa781e97effe7d5c6c47fc1664c47b/allure_pytest-2.16.2-py3-none-any.whl (12 kB)
Collecting charset_normalizer<4,>=2 (from requests==2.34.2->-r requirements.txt (line 1))
  Downloading https://pypi.tuna.tsinghua.edu.cn/packages/82/78/7913aa5816c1606298274f47caf208efdd4245a0da1e309a13e518cc007b/charset_normalizer-3.5.3-cp312-cp312-win_amd64.whl (214 kB)
```

#### 第 2 条命令：跑用例

**输入：**

```bash
python -m pytest --alluredir=reports/allure-results
```

**输出：**

```text
19 passed in 28.37s
```

- 证明"新机器"上，用例也能正常跑

#### 第 3 条命令：出报告（allure CLI 是全局的 Java 程序，不受 venv 影响）

**输入：**

```bash
allure generate reports/allure-results -o reports/allure-report --clean
```

**输出：**

```text
Report successfully generated to reports\allure-report
```

| 判据 | 结果 |
|---|---|
| `pip list` 初始只有 pip 一个包（Python 3.12 venv） | ✅ |
| `pip install -r` → `Successfully installed` **14 个包**（requirements 只写 3 行） | ✅ |
| `allure-python-commons` 被自动拉下来 | ✅ 证明依赖树自动解 |
| `pytest --alluredir=reports/allure-results` | ✅ **19 passed in 28.37s** |
| `allure generate ... --clean` | ✅ `Report successfully generated to reports\allure-report` |
| `pip list` 三个版本精确匹配 requirements.txt | ✅ requests 2.34.2 / pytest 9.2.0 / allure-pytest 2.16.2 |

环境：12/05 新建 venv（Python 3.12.10，初始只有 pip）+ SSH clone（443 端口当时不可达）。

### 1.4 反向验证：缺 allure-pytest 时是「报错」，不是「静默空目录」

- **反向验证（12/05）**：卸掉 `allure-pytest` 后跑 `pytest --alluredir=...`：
  报 `error: unrecognized arguments: --alluredir`，**退出码 4（用法错）**。
  → **报错说"参数不认识"，真正原因是"插件缺失"**；退出码 4 ≠ 用例失败（1）。
- 「不报错但目录空」是另一种场景：**用例收集为 0**（退出码 5），不是缺插件。

| 验证 | 怎么造 | 会看到 | 真正原因 |
| --- | --- | --- | --- |
| ① 缺插件 | pip uninstall -y allure-pytest | error: unrecognized arguments: --alluredir=...，退出码 4 | 插件没装，没人注册这个参数 |
| ② 收集为空 | pytest --alluredir=... -k 绝不匹配 | no tests ran，退出码 5，results 里没有 *-result.json | 一条用例都没收集到 |
| ③ 忘了 generate | 只跑 pytest，不跑 allure generate | results 有文件、没有报告 | 这是两步，不是一步 |

**① 的做法：**

```bash
pip uninstall -y allure-pytest
python -m pytest --alluredir=reports/allure-results ; echo "exit=$?"
```

**期望输出：**

```text
# ERROR: usage: python -m pytest [options] ...
# python -m pytest: error: unrecognized arguments: --alluredir=reports/allure-results
# exit=4
```

**② 的做法：**

```bash
rm -rf reports/allure-results
python -m pytest --alluredir=reports/allure-results -k 绝不匹配 ; echo "exit=$?"
ls reports/allure-results 2>/dev/null | wc -l 
```

**期望输出：**

```text
19 deselected in 0.05s
exit=5

0
```

## 二、flaky 量化

### 2.1 第一步：手跑 5 轮

| 轮次 | passed | failed | 失败的是哪条 |
| --- | --- | --- | --- |
| 1 | 19 | 0 | 无 |
| 2 | 19 | 0 | 无 |
| 3 | 19 | 0 | 无 |
| 4 | 19 | 0 | 无 |
| 5 | 19 | 0 | 无 |

### 2.2 助手用工具交叉验证

| 轮次 | passed | failed | 失败的是哪条 |
| --- | --- | --- | --- |
| 1 | 19 | 0 | 无 |
| 2 | 19 | 0 | 无 |
| 3 | 19 | 0 | 无 |
| 4 | 19 | 0 | 无 |
| 5 | 18 | 1 | test_product_detail[id=0] |

### 结论

- **用例依赖公网**：19 条里 16 条打 `https://dummyjson.com`，网络抖动会导致偶发失败。
- **稳定性实测（2026-12-05）**：本机连跑 5 轮 95 条次全过；**助手独立跑 5 轮时 1 次失败**，
  错误为 `requests.exceptions.*`，失败的用例是 `test_product_detail[id=0]`，单条重跑 3 次全过。
- **判定：环境型 flaky（公网依赖），非用例缺陷。** 12/02 也出现过一次（`test_product_not_found`，同类异常）。
- **注意**：95 条次 0 失败在 1% 故障率下也有约 38% 概率发生 → **全绿不能证明“不受网络影响”**。
- **复现**：`for i in 1 2 3 4 5; do python -m pytest -q 2>&1 | tail -1; done`

## 三、tools/probe.py

### 3.1 需求

- 扫 testcases/*.py 里的 def test_，输出 18 行 markdown 清单，并与 data/coverage.csv 的 18 行对账。

### 3.2 最小实现

代码：[tools/probe.py](../project1/tools/probe.py)

### 3.3 输出与结论

| # | 文件 | 用例 |
|---|---|---|
| 1 | test_auth_negative.py | `test_me_without_token` |
| 2 | test_auth_negative.py | `test_me_with_bad_token` |
| 3 | test_login_data.py | `test_login_fails[wrong-password]` |
| 4 | test_login_data.py | `test_login_fails[no-such-user]` |
| 5 | test_login_data.py | `test_login_fails[missing-password]` |
| 6 | test_login_data.py | `test_login_fails[empty-both]` |
| 7 | test_products.py | `test_product_detail[id=1]` |
| 8 | test_products.py | `test_product_detail[id=0]` |
| 9 | test_products.py | `test_product_detail[id=abc]` |
| 10 | test_products.py | `test_products_list_limit` |
| 11 | test_products.py | `test_products_list_limit_zero_means_all` |
| 12 | test_products.py | `test_products_skip_beyond_total` |
| 13 | test_products.py | `test_products_search_empty` |
| 14 | test_products.py | `test_products_list_bad_limit` |
| 15 | test_products.py | `test_products_search_without_q` |
| 16 | test_smoke.py | `test_login_success` |
| 17 | test_smoke.py | `test_me_with_token` |
| 18 | test_smoke.py | `test_product_not_found` |

pytest 收集到：19 条（含守门员 1 条）
接口用例：    18 条
覆盖矩阵：    18 行
对账：数量一致 ✅
