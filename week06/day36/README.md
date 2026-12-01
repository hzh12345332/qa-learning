# Day 36 ｜ 从 3 条到 18 条：用例从哪来 + 数据驱动

产出：

| 文件 | 内容 |
|---|---|
| `testcases/test_products.py` | 7 个函数 → **9 条用例**（`detail` 参数化 3 组 + 4 条边界 + 2 条加分项） |
| `testcases/test_login_data.py` | 1 个函数 → **4 条用例**（读 `data/login.csv`） |
| `testcases/test_auth_negative.py` | 2 条（不带 token / 坏 token） |
| `testcases/test_smoke.py` | 3 条（**Day 35 的，一个字没动**） |
| `data/login.csv` | 4 行负向数据，`case` 列当用例 id |
| `api/product_api.py` | + `list()` / `search()`；**`if limit is not None`** 是今天的关键一行 |
| `api/auth_api.py` | `me(token=None)`，支持「不带 token」这种调用 |
| `run_all.sh` | 11/30 的加练：串跑 test/prod，任一失败则脚本退出码非 0 |

**跑一遍**：

```bash
cd /d/work/qa-learning

python -m pytest                     # 18 passed
python -m pytest -m smoke            # 2 passed, 16 deselected
python -m pytest --collect-only -q   # 按文件数：2 / 4 / 9 / 3
bash week06/project1/run_all.sh      # 两行，各 exit=0
```

## 今天搞清的九点

1. **用例从哪来**：不是"想到什么测什么"，是 **接口清单 × 输入空间五类 × 实测预期** 交叉出来的。
2. **预期必须先实测**：今早敲了 14 个请求才敢写断言。文档没写的、直觉常错的，一律先打一次。
3. **三个反直觉**：`limit=0` 返回**全部**（不是 0 条）、错密码与不存在用户返回**同一个** message、空搜索是 **200 + 空数组**（不是 404）。
4. **`parametrize` 三要素**：参数名 / 数据列表 / `ids`。`ids` 让报告里的名字回答「这是什么情况」，不是「数据长什么样」。
5. **什么时候参数化**：**逻辑一样、只有数据不同**才合并；断言的东西不一样就分开写，**函数名就是文档**。
6. **`if limit is not None` ≠ `if limit:`**：`0` 会被当成 `False` 吃掉，`limit=0` 变成「不传」，边界用例当场变红。
7. **CSV 三件套**：`DictReader`（按列名取）/ `newline=""`（官方要求）/ `int()`（CSV 读出来全是字符串）。
8. **数据驱动的判据**：往 CSV 加一行 → 用例 +1，**代码一个字不改**。
9. **`WHERE` 筛行，`HAVING` 筛组**（SQL 加练）：问「每一组里有没有 X」，就必须 `HAVING` + 条件聚合。

## 备注（今天的坑）

- **手册两次漏给代码**：`skip_beyond_total` / `search_empty`、`test_auth_negative.py` 只在清单里出现，没有代码块。**都是自己数函数时发现的**。
- **实验做完忘了改回**：`if limit:` 留在 `product_api.py` 里，全量 `1 failed` —— 报错正好是「期望 194 条，实际 30」。
- **CSV 忘 `int()`**：报 `期望 400，实际 400` 却失败 —— 因为一个是 `"400"`（字符串）一个是 `400`（整数），`%s` 把类型差异抹平了。**报错信息本身会骗你。**
- **`parametrize` 的第二个元素被 `_` 丢弃**：探测脚本里 `cases=[('/auth/login', 'nobody / whatever')]` 加 `for path,_ in cases`，第二个元素一次都没用到，所以 POST 出去是空 body。

## 硬指标验收

**重排表 #21 第 2/3 天**：「项目 1 v1：接口自动化框架，跑通 3 条用例 + Allure」

| 项 | 今天 | 状态 |
|---|---|---|
| 用例数 ≥ 10 | **18 条** | ✅ |
| 数据驱动（加数据不改代码） | 4 行 CSV，加一行 +1 条 | ✅ |
| 分层守住 | `api/` 无 `assert`；`requests` 只在 `api_client.py`；用例里无硬编码 URL | ✅ |
| 冒烟 2 条 | `-m smoke` → `2 passed, 16 deselected` | ✅ |
| 失败时有现场 | `请求快照` 段（Day 35 那套还在工作） | ✅ |
| Allure 报告 | —— | ⬜ 12/02 |
| 项目自带 `pytest.ini`（能单独拷走） | 现在还靠 repo 根那份 | ⬜ 12/02 定 |

## 加练

| 日期 | 技能 | 题目 | 状态 | 卡在哪 |
|---|---|---|---|---|
| 11/30 | Shell | 项目 1 串跑 test/prod（`run_all.sh`） | ✅ | 直接敲 `run_all.sh` 报 `command not found`（PATH 不含 `.`）；`\| tail -1` 会让 `$?` 变成 `tail` 的 0 |
| 12/01 | SQL | 从用例矩阵查「没有非法类的接口」 | ✅ | 一开始想用 `WHERE kind='非法'`，它把「没有非法」的接口整组删掉了 → 必须 `HAVING` + `SUM(CASE WHEN)` |

**SQL 练习环境**：`sql_practice` 库（MySQL 8.0.32，本机 3306），脚本在 `练习/sql/2026-12-01-查出没有非法类用例的接口.sql`（自包含，可重跑）。

## 明天（12/02 周三）：Allure 报告 + README

**项目 1 的最后一天（#21 第 3/3 天）。** 不加用例，只做两件"能被别人用"的事：

| 活 | 产出 |
|---|---|
| 装 Allure + `--alluredir` | 一份能打开的 HTML 报告（用例名 / 耗时 / 失败详情） |
| 写 `week06/project1/README.md` | 别人拿到能跑：装什么、怎么跑、报告在哪、目录怎么分层 |
| **决定一件事** | `project1/` 要不要自带 `pytest.ini`（让项目能单独拷走） |

**周验收（M2）**：项目 1 能在**新机器**上 3 条命令跑起来，出 Allure 报告。
