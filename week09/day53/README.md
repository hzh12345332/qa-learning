# Day 53 ｜ 项目 1 接入 Jenkins 收尾：定时构建 + 构建参数 + JUnit 报告

**定时 / 轮询让它自己跑，参数让它按需跑，JUnit 让 Jenkins 看懂结果 —— #30「定时跑通」到手。**

## 产物

| 文件 / 位置 | 作用 |
|---|---|
| `week06/project1/Jenkinsfile` | 参数化 `PYTEST_ARGS`；`构建镜像`（`rm -rf reports` → `docker build`）→ `跑测试`（`mkdir -p` + `docker run --rm --user "$(id -u):$(id -g)" -v "${WORKSPACE}/week06/project1/reports:/app/reports" ... -p no:cacheprovider --junitxml=reports/junit.xml ${PYTEST_ARGS}`）→ `出结果` → `环境变量`（12/19 加练）→ `post { always junit }` + success / failure |
| `week09/day53/01-CI定时构建与测试报告笔记.md` | 419 行：定时构建 / Poll SCM / 构建参数 / JUnit 报告 / 今日 3 题 / 今日问答 5 题 |
| 服务器 job `day52-project1` 触发器 | Build periodically **`H 2 * * *`** + Poll SCM **`H/15 * * * *`** |
| `题库/QA-索引.md` | Q119–Q121 已同步（总 127 条；Q119 🔁、Q120 ✅、Q121 ✅） |

## 实测结果

| 动作 | 结果 |
|---|---|
| 12/19 加练（`环境变量` stage） | Build #6：`构建号=6` / `任务名=day52-project1` / `工作区=/var/lib/jenkins/workspace/day52-project1`；day52 README 已打勾 |
| Build periodically（`H/2 * * * *` 演示） | 到点自动构建，Console 第一行 `Started by timer`（#7/#8/#9/#12 受 GitHub 网络波动影响失败） |
| Poll SCM（`*/2 * * * *` 演示） | 无提交时轮询日志 `No changes` 不构建；空提交 `93798aa` → #14 `Started by an SCM change` |
| 参数化（`PYTEST_ARGS`） | #16 留空 → `19 passed in 17.06s`；#17 `-m smoke` → `2 passed, 17 deselected in 3.40s`；#18 `testcases/test_auth_negative.py` → `2 passed in 1.76s`；首次跑完才出现 Build with Parameters |
| JUnit 最小闭环（`ef33207`，构建于 #21 `2f59674`） | `19 passed in 21.57s` + `Recording test results`；Test Result 19 tests / 0 failures |
| `junit` 进 `post always`（#22 `1246692`） | `19 passed in 22.15s` + `Recording test results`（失败时也能发布） |
| 构建前清旧报告（#25 `73719f7`） | `19 passed in 27.97s` + `Recording test results` |
| `--user 116:122` + `-p no:cacheprovider`（#28 `5c55145`） | `docker run --rm --user 116:122 -v ...` → `19 passed in 27.82s`（无 warning）；`junit.xml` 属 `jenkins:jenkins`（22:02 实测） |
| 收工排程 | Build periodically `H 2 * * *` + Poll SCM `H/15 * * * *`（`config.xml` 实测） |

## 怎么跑

```bash
# 本地：改 Jenkinsfile → 提交 → push（Poll SCM 最多 15 分钟自动触发，或手点 Build Now）
cd /d/work/qa-learning
git add week06/project1/Jenkinsfile
git commit -m "ci: ..."
git push

# 访问 Jenkins（SSH 隧道，窗口别关）→ 浏览器 http://localhost:8080
ssh -N -L 8080:127.0.0.1:8080 qa
# job day52-project1 → Build with Parameters（PYTEST_ARGS 留空 = 19 条；-m smoke = 2 条）
```

## 今天踩的坑

- **`sh '...'` 单引号里写 `${params.PYTEST_ARGS}`** → Groovy 不展开，`params.` 原样交给 dash → `Bad substitution`（exit 2）；单引号里要用 shell 变量 `${PYTEST_ARGS}`，双引号里才用 `${params.PYTEST_ARGS}`
- **单引号字符串被断行**（`d39a286` 的 `docker run` 命令被回车断成 3 行）→ Groovy 编译报错 `expecting ''', found '\n'`（#26 FAILURE）；`sh '...'` 必须一整行（要换行用 `sh '''...'''`）
- **GitHub 网络波动**：`GnuTLS recv error (-110)` / `RPC failed; curl 16 Error in the HTTP2 framing layer` / 连接超时 130s → retry；**fetch 失败没记录 revision → 下一轮轮询会再当新提交自动重试**；checkout 之后失败（测试 / 脚本）不会自动重试
- **文档 commit 也触发 Poll SCM**：轮询只比 remote HEAD，不看文件路径（`手册构建手册.md` 的 docs 提交也触发了一次构建）
- **`mkdir -p` 与 `--user` 管的是两层**：`mkdir -p` 在宿主机以 jenkins 跑（目录归 jenkins）；`--user 116:122` 让容器内进程也用 jenkins 的 uid:gid（文件属 jenkins）。让 Docker 自动建目录 → 目录属 root → jenkins `rm -rf` 报 `permission denied`
- **`junit` 放 `post always`**：测试失败后面的 stage 不跑；`allowEmptyResults: true` 防「没报告文件」再报错；构建前 `rm -rf reports` 防旧报告被当本次结果
- **声明式 `parameters` 第一次跑完才生效**：push 后第一次还是 Build Now（默认值），跑完刷新才出现 Build with Parameters
- **`--junitxml` 的路径对齐**：容器内相对 `/app` → `/app/reports/junit.xml`；`-v` 挂到 `${WORKSPACE}/week06/project1/reports`；`junit` 读相对 workspace 根的 `week06/project1/reports/junit.xml`

## 判据验收（重排表 #30）

| 判据 | 结果 |
|---|---|
| 定时构建：Build periodically 能用 | ✅ `H 2 * * *`（演示用 `H/2` 实测出 `Started by timer`） |
| 轮询：Poll SCM 有新提交才跑 | ✅ `H/15 * * * *`；空提交 → `Started by an SCM change`；无提交 → 不构建（轮询日志 `No changes`） |
| 构建参数 | ✅ `PYTEST_ARGS`：`-m smoke` → 2 条；留空 → 19 条 |
| JUnit 报告进 Jenkins | ✅ Test Result 19 tests / 0 failures；`post always` + `allowEmptyResults` + 清旧报告 + `--user` |
| 今日 3 题（Q119–Q121） | ✅ 题库已同步（127 条） |
| 今日问答 5 题 | ✅ **5/5 全对** |

## 加练（12/22 周二早上做）

给定时跑的流水线加「构建保留策略」—— 只留最近 20 次构建（见 Day 53 手册 §12）：

```groovy
    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
```

- [x] 跑完一次后，Configure 页出现 **Discard old builds** 勾选，**Max # of builds to keep = 20**（12/22 实测：commit `260604f` → #31 `19 passed in 14.99s`，Configure 页已确认）
- [x] 能说出为什么定时任务要配它（构建记录 / 日志 / 报告会一直累积）
- [x] 写成 / 没写成，卡在哪（✅ 完成）

## 明天（12/22 周二 Day 54 · #31）

**报告推送（企业微信 / 邮件）+ GitHub Actions（可砍）** —— 12/23 必须开始项目 3。
