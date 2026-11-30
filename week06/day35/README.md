# Day 35 ｜ 项目 1 开工：把前五天的零件装成一台机器

产出：

| 文件 | 内容 |
|---|---|
| `week06/project1/conftest.py` | `--env` + `cfg`(session) + `trace` + `client`(ApiClient) + `pytest_runtest_makereport` |
| `week06/project1/config/{test,prod}.json` | 两份环境配置（`prod` 只差 `timeout`，是占位） |
| `week06/project1/utils/api_client.py` | `ApiClient`：拼 baseUrl + 默认超时 + 复用 Session |
| `week06/project1/utils/asserts.py` | 五个断言函数（从 `week05/common/` 复制 —— 项目要自包含） |
| `week06/project1/api/auth_api.py` | `login` / `me` |
| `week06/project1/api/product_api.py` | `detail` |
| `week06/project1/testcases/conftest.py` | `auth_token`（session 级，自己 new 一个客户端） |
| `week06/project1/testcases/test_smoke.py` | 三条用例：登录 / 鉴权链 / 404 反向 |
| `week06/project1/testcases/t_snap.py` | 故意失败的演示（**不以 `test_` 开头，不参与收集**） |
| `week06/project1/requirements.txt` | `requests==2.34.2` / `pytest==9.2.0` |
| `../../pytest.ini` | `testpaths = week06/project1/testcases`，`pythonpath` 两行 |
| `week06/project1/data/` `report/` | 空壳 + `.gitkeep`（明天 / 12/02 填） |

**跑一遍**：

```bash
cd /d/work/qa-learning

python -m pytest                 # 3 passed
python -m pytest -m smoke        # 2 passed, 1 deselected（第 3 条是反向，没标 smoke）
python -m pytest -s --env=prod   # [cfg] prod.json -> timeout: 30
python -m pytest --env=uat       # 退出码 4（命令行用法错，不是用例失败）
```

## 今天搞清的九点

1. **`week06/` 是周容器，`project1/` 才是项目本体** —— 代码和日志分开放。
   理由不是好看：12/03 的 Playwright 要有地方放；`ls week06` 不该一半代码一半笔记。
2. **`cfg` 的锚点是「文件自己」**：`Path(__file__).parent`。
   三种写法实测：换个 rootdir 跑，相对路径和 `rootpath` 都变 `False`，只有它是 `True`。
3. **URL 拼接的所有权转移了**：day34 是「每条用例自己拼」（6 处副本），今天是 `ApiClient.request()` 里 **1 处**。
   用例里 `grep -c "https://"` = **0**。
4. **三层边界**：`client` 管怎么发 / `api` 管发什么 / 用例管期望什么。
   `api/` 里**不许写 `assert`** —— 同一个接口，正向用例要 200、反向要 404。
5. **`auth_token` 自己 new 客户端**：session 级不能声明 `client`（function 级），否则 `ScopeMismatch`。
   **长命的不能依赖短命的。**
6. **失败快照记的是 `resp.request.url`**（不是 `resp.url`）—— 重定向时它才是「我真正发出去的」。
7. **404 要断 `message`**：实测两种 404 —— 业务 404 是 JSON + `message`，路径 404 是 HTML 页。
   只断状态码的话，路径写错也绿灯。
8. **`-q` 会抵消 `-v`**：`addopts = -q` 的日子里想看到用例名，要 **`-vv`**。
9. **`t_snap.py` 改名而不是删**：`--collect-only` 实测只收集 3 条，演示文件留着不污染全量。

## 备注（今天的坑）

- **照抄 day34 的 conftest，只改了 `cfg` 路径** → `client` 还是 `requests.Session()`，用例写 `client.post("/auth/login")` 立刻
  `MissingSchema: Invalid URL '/auth/login'`。因为「拼域名」那一跳没人做了。
- **「只去硬编码」是错觉**：conftest 里没硬编码了，但每条用例还得 `cfg["baseUrl"] + ...` —— 硬编码搬了个家，而且变成表达式，`grep "https://"` 抓不到。
- **笔记里的数据流图抄了上周的**：路径写成 `week05/day34/config/prod.json`，还多一跳 `env fixture`（今天没有这个 fixture）。两处都是过期的。
- **`pytest.ini` 只加 `pythonpath`、漏了 `week05/common`** → 上周的用例立刻 `ModuleNotFoundError`。删配置项之前先 grep 谁在用。

## 硬指标验收

**重排表 #21**：「项目 1 v1：接口自动化框架，跑通 3 条用例 + Allure」（困难 / 18 h / 3 天，产出 ★ 项目 1）

| 项 | 今天 | 状态 |
|---|---|---|
| 六层目录 + 配置 / 客户端 / 接口 / 用例四层打通 | `week06/project1/` | ✅ |
| 3 条用例跑通 | `3 passed` | ✅ |
| 失败时有现场 | `请求快照` 段 | ✅ |
| 项目能一条命令跑（`pip install -r` + `pytest`） | 需要 repo 根的 `pytest.ini` | ⚠️ 一半 |
| Allure 报告 | —— | ⬜ 12/02 |
| 项目自带 `pytest.ini`（能单独拷走） | 现在还靠 repo 根那份 | ⬜ 12/02 定 |

**M2 的「新机器 3 条命令跑起来」今天只兑现了一半** —— 差 Allure，和一份让 `project1/` 自包含的 ini。

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 11/30 | Shell | 给项目 1 写 `run_all.sh`：跑 test+prod，只留最后一行，失败要传染退出码 | ⬜ **没做，12/01 早上补** | |

**要补的具体内容**（手册 §12）：

```bash
# week06/project1/run_all.sh
#!/usr/bin/env bash
cd "$(dirname "$0")/../.." || exit 1

fail=0
for env in test prod; do
    out=$(python -m pytest --env=$env 2>&1)
    code=$?
    echo "$env: $(echo "$out" | tail -1) (exit=$code)"
    [ $code -ne 0 ] && fail=1
done
exit $fail
```

**判据**：输出两行（`test: 3 passed ... (exit=0)`）；把 `prod.json` 的 `baseUrl` 改坏 → `prod` 那行非 0，**脚本退出码也非 0**。

## 明天（12/01 周二）：补到 10 条用例

不加新层，只加用例 + 数据驱动：

| 活 | 产出 |
|---|---|
| 3 条 → 10 条 | 登录失败（401）/ 商品列表（limit）/ 商品详情（正向）/ 非法 id / 用户列表 |
| 账号密码搬进 `data/login.csv` | `parametrize` + `ids` —— **加数据不加代码** |
| 判据 | 新加用例只改数据文件，不改 `testcases/` |

**明早第一件事：把 `run_all.sh` 补上**（15 分钟，别拖到晚上）。
