# Day 54 ｜ 报告推送 + GitHub Actions：让结果自己送到手上

**构建结果推到手机（企业微信 webhook + 凭据 + `post always`），再让 GitHub 的 runner 跑同一套测试（Actions）。**

## 产物

| 文件 / 位置 | 作用 |
|---|---|
| `week06/project1/ci/notify.py`（38 行） | 通知脚本：读 `WECOM_WEBHOOK` + `BUILD_RESULT` / `JOB_NAME` / `BUILD_NUMBER` / `PYTEST_ARGS` / `BUILD_URL` → 拼消息 → POST JSON → 判 `errcode` |
| `week06/project1/Jenkinsfile` | `options { buildDiscarder(... '20') }`；`post always`：`junit` + `withEnv(["BUILD_RESULT=${currentBuild.currentResult}"])` + `withCredentials([string(credentialsId: 'wecom-webhook', variable: 'WECOM_WEBHOOK')])` + `sh 'python3 week06/project1/ci/notify.py'` |
| `week06/project1/.dockerignore` | 加 `ci/`（`notify.py` 不进测试镜像） |
| `.github/workflows/project1-tests.yml`（25 行） | GitHub Actions：`on.push`（main + `paths`）/ `workflow_dispatch` → `setup-python 3.12` → `pip install` → `python -m pytest`（`working-directory: week06/project1`） |
| Jenkins 凭据 | System → 全局凭据 (unrestricted) → Secret text，**ID `wecom-webhook`** = 企微群机器人 webhook（不进 Git） |
| `week09/day54/01-报告推送与GitHubActions笔记.md` | 224 行：buildDiscarder / webhook 通道 / 凭据 + post always 通知 / GitHub Actions / 今日 3 题 / 今日问答 5 题 |
| `题库/QA-索引.md` | Q122–Q124 已同步（总 **130** 条；三条均 🔁） |

## 实测结果

| 动作 | 结果 |
|---|---|
| 12/22 加练：buildDiscarder（#31 `260604f`） | `19 passed in 14.99s`；Configure 页 `Discard old builds` + `Max # of builds to keep = 20` |
| 企微群机器人 + `curl` | `{"errcode":0,"errmsg":"ok"}`，手机收到测试消息 |
| B2 通知最小闭环（#35 `18a3f23`） | `19 passed in 16.28s` + `Recording test results` + `notify: 200 {"errcode":0,"errmsg":"ok"}`；手机收到【SUCCESS】#35 |
| 失败也发（#36，Build with Parameters `PYTEST_ARGS=-k not_exist`） | `19 deselected`；`ERROR: script returned exit code 5`；`Finished: FAILURE`；`notify: 200`；手机收到【FAILURE】#36 |
| 恢复默认参数（#37） | `19 passed in 21.25s`；手机收到【SUCCESS】#37 |
| GitHub Actions run #1（`57d311b`） | workflow `project1-tests`，job `test` 成功（10 秒）；日志「**19 个测试用例通过，耗时 1.68 秒**」；1 warning（action 版本提示，不影响） |
| `.dockerignore` 加 `ci/`（#39 `cd2dcea`） | `19 passed in 19.42s` + `notify: 200`；Actions 也被 `week06/project1/**` 路径触发 |
| 网络波动（#32 / #34） | fetch 失败 `fatal: expected flush after ref listing` → **流水线没启动 → 不发通知** → 下一轮 Poll SCM 自动重试 |

## 怎么跑

```bash
# 手工验证 webhook（服务器上；WECOM_WEBHOOK = 凭据里的完整 URL，平时别明文贴）
ssh qa
curl -s -X POST '<webhook地址>' -H 'Content-Type: application/json' \
  -d '{"msgtype":"text","text":{"content":"Jenkins 测试消息"}}'

# Jenkins：Build Now → 成功后手机收到【SUCCESS】
# 失败通知验证：Build with Parameters → PYTEST_ARGS = -k not_exist
# GitHub Actions：push 改到 week06/project1/** 的 commit，或 Actions 页面 Run workflow
```

## 今天踩的坑

- **fetch 阶段失败（网络波动）→ 流水线没启动 → `post always` 不执行 → 不发通知**（#32/#34）；下一轮 Poll SCM 会重试
- **通知放 `post always`**：`-k not_exist` 让 `跑测试` stage 红（exit 5），但 post 照跑 → 发【FAILURE】
- **凭据放 Jenkins（Secret text，ID `wecom-webhook`）**，不写进 Jenkinsfile —— 仓库公开，URL 里的 key 就是口令
- **`currentBuild.currentResult` 是 Groovy 值**，要用 `withEnv(["BUILD_RESULT=..."])` 注入成环境变量，`sh` / `notify.py` 才读得到
- **企微返回 HTTP 200 ≠ 成功**：看响应体 `errcode`；`notify.py` 判 `"errcode":0`，否则 exit 1
- **`BUILD_URL` 是 `http://localhost:8080/...`** → 手机打不开（边角；电脑要开 SSH 隧道）
- **通知自己失败会让构建变红**（凭据被删 / ID 错 / 企微不通）→ 可用 `catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE')` 吞掉（进阶）；「通知坏了不通知你」是这个方案的边界
- **`.github/` 放仓库根目录**（不是项目子目录）：`qa-learning/.github/workflows/project1-tests.yml` —— workflow 是仓库级的
- **`paths` 过滤按「改动文件路径」、不看 commit message**：docs / 笔记 / 题库提交不触发 Actions；Jenkins Poll SCM 不看路径（`f5c9254` 的 docs 提交 #33 也跑了一次）
- **Actions runner 每次全新**：必须每步 `pip install`（没缓存，要缓存配 `actions/cache`）；也用不了你服务器上的镜像/内网

## 判据验收（重排表 #31）

| 判据 | 结果 |
|---|---|
| 报告推送到手（企业微信 / 邮件） | ✅ 企微群机器人 + 凭据 + `notify.py` + `post always`；#35【SUCCESS】/ #36【FAILURE】/ #37【SUCCESS】 |
| 失败也能收到通知 | ✅ `-k not_exist` → FAILURE 通知 |
| GitHub Actions（**可砍**） | ✅ run #1 绿，`19 passed` |
| 今日 3 题（Q122–Q124） | ✅ 题库已同步（130 条，均 🔁） |
| 今日问答 5 题 | **3 ✅ 2 ⚠️**（Q2 漏 `catchError` 解法；Q4「Actions 不拉代码」不准确） |

## 加练（12/23 周三早上做）

通知带上 junit 统计（`tests` / `failures`，读 `week06/project1/reports/junit.xml`）——见 Day54 手册 §12：

- [ ] 通知里出现 `测试：19 条用例，失败 0 条`（以实际数字为准）
- [ ] 能说出 `tests` / `failures` 从 `<testsuite tests=".." failures="..">` 读
- [ ] 写成 / 没写成，卡在哪

## 明天（12/23 周三 Day 55 · #32）

**项目 3 ①：需求梳理 + 三类数据源** —— 从 12/23 起两周围着项目 3 转（M4：12/28–1/3 末 项目 3 能演示 + 简历终稿）。
