# 项目 2 ｜ saucedemo UI 自动化

## 一、它是什么

测试 saucedemo.com 的 UI 自动化流程，**6 条用例**覆盖 6 个场景：
登录成功 / 锁定用户被拒 / 加购 / 查看购物车 / 移除商品 / 登出。

## 二、怎么跑

**装依赖:**

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium      # ← 装浏览器内核
```

**跑用例：**

```bash
python -m pytest -q
```

**期望结果：**

```text
6 passed
```

> 用例失败会自动截图到 `report/screenshots/`（运行产物，不进 git）。

## 三、结构

```text
week07/project2/
├── config/
│   └── settings.py          # 环境配置：BASE_URL / TIMEOUT_MS（不放账号）
├── base/
│   └── base_page.py         # 通用动作：goto / loc / click / fill / text_of
├── pages/
│   ├── login_page.py        # 登录页：open / login / error_text
│   ├── inventory_page.py    # 商品页：加购 / 角标 / 开菜单 / 登出
│   └── cart_page.py         # 购物车：商品名 / 数量 / 去结算 / 移除 / 继续购物 / 角标
├── tests/
│   ├── test_flows.py        # 5 条核心流程
│   └── test_remove.py       # 1 条：移除购物车商品
├── conftest.py              # browser / page 两个 fixture
└── pytest.ini               # testpaths + pythonpath
```

## 四、判据

三条命令，**都该无输出**：

```bash
grep -rn 'data-test' tests/
grep -rn 'page\.' tests/
grep -rnE '[A-Z][a-zA-Z]+Page\.' tests/
```

各自在挡什么：

| 命令 | 挡什么 |
| --- | --- |
| `grep 'data-test'` | 定位器漏进测试 |
| `grep 'page\.'` | 测试直接操作浏览器 |
| `grep 'Page\.'` | 引用 Page 的类常量 |

## 五、已知限制

1. 公网耗时波动（20–48s）
2. performance_glitch_user 没纳入
3. 购物车状态只靠 context 隔离（服务端数据没测过）

## 六、封版记录

> 2026-12-09

- **6 条用例**，覆盖 5 条核心流程 + 移除
- **失败自动截图** + **超时自动重试**（`--reruns`）

## 七、复验记录

**2026-12-13｜空环境复验**（项目 1 是 12/05 真机复验，项目 2 是 12/13 补做）

```bash
python -m venv .venv-check
source .venv-check/Scripts/activate      # Git Bash 是 Scripts，不是 bin
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -q

# 跑完清理
deactivate
rm -rf .venv-check
```

```text
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\work\qa-learning\week07\project2
configfile: pytest.ini
plugins: allure-pytest-2.16.2, rerunfailures-16.7
collected 6 items

tests\test_flows.py .....
tests\test_remove.py .
6 passed in 16.13s
```

> **venv 跑完即删**（`.gitignore` 已挡 `.venv*/`）。
> **证据是这段输出，不是那个目录** —— 目录只是 `requirements.txt` 装出来的几百 MB 副本，
> 真正要留的是「从零装依赖 → 6 passed」这条轨迹。

