# Day 54 ｜ 报告推送 + GitHub Actions：让结果自己送到手上

> 日期：2026-12-22（周二）｜ 任务 #31
> 产出：`week06/project1/ci/notify.py` + `.github/workflows/project1-tests.yml` + `week09/day54/`

## 一、今天做成了什么

- 把通知从网页发送到我手机上，并且让 GitHub 的机器帮我跑测试

## 二、构建保留策略（buildDiscarder）

**添加：**

```text
    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
```

**结果：**

- 自动触发后打开 Configure 页
- 看到 Discard old builds 已勾选，Max # of builds to keep = 20
- 构建仍然 19 passed

**为什么要加保留策略：**

- 定时构建是「无人值守」的 —— 不设上限，历史记录和磁盘就会一直涨。
- 自动化跑起来之后，接着要想的就是「别让它失控」。

## 三、通知通道：企业微信群机器人 webhook

### 3.1 出问题怎么排查

| 情况 | 先查 |
| --- | --- |
| invalid webhook url / errcode 非 0 | URL 复制错了 / 机器人被删了 / key 不完整 |
| curl: (28) timed out 或连不上 | 服务器出网（qyapi.weixin.qq.com 12/22 实测可达） |
| 返回成功但群里没消息 | 发到别的群了？看一下是不是那个机器人所在的群 |

### 3.2 第一步：建 Jenkins 凭据

**位置：**

```text
系统管理 → 凭据 → System → 全局凭据 (unrestricted)
```

**填写：**

| 字段 | 填什么 |
| --- | --- |
| Kind | Secret text |
| Scope | Global |
| ID | wecom-webhook（Jenkinsfile 里靠这个 ID 取） |
| Secret | 完整的 Webhook 地址（`https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=...`） |
| Description | 企业微信群机器人（Day54） |

### 3.3 第二步：通知脚本 week06/project1/ci/notify.py

**环境变量从哪来：**

| 变量 | 谁给的 |
| --- | --- |
| WECOM_WEBHOOK | Jenkinsfile 里 withCredentials 从凭据 wecom-webhook 解出来 |
| BUILD_RESULT | Jenkinsfile 里 withEnv 注入（currentBuild.currentResult） |
| JOB_NAME / BUILD_NUMBER / BUILD_URL / PYTEST_ARGS | Jenkins 内置 / 构建参数（Day 53 学过的那批环境变量） |
| （脚本里）json.dumps → POST | 把消息变成 JSON 发给 webhook（curl 的 Python 版） |

### 3.4 第三步：改 Jenkinsfile 的 post 块

| 片段 | 意思 |
| --- | --- |
| `junit ...` 先跑 | 先把 Test Result 发布（沿用昨天的） |
| `script { ... }` | post 块里要写 Groovy 逻辑（withEnv / withCredentials）时用它包住 |
| `withEnv(["BUILD_RESULT=${currentBuild.currentResult}"])` | 把「这次构建的结果」（SUCCESS / FAILURE）变成环境变量 `BUILD_RESULT` —— 脚本只能读环境变量，读不到 Groovy 对象 |
| `withCredentials([string(credentialsId: 'wecom-webhook', variable: 'WECOM_WEBHOOK')])` | 从 Jenkins 凭据取出 Secret text → 只在块内注入成环境变量 WECOM_WEBHOOK；日志里出现这个值会被打码 |
| `sh 'python3 week06/project1/ci/notify.py'` | 在宿主机用 python3 跑脚本（sh 的 cwd = workspace 根） |
| 放 post always | 成功、失败都会执行 → 两种结果都发通知（沿用昨天 junit 的教训） |

### 3.5 输出

```text
[Pipeline] junit
Recording test results
[Pipeline] withEnv
...
[Pipeline] withCredentials
...
[Pipeline] sh
+ python3 week06/project1/ci/notify.py
notify: 200 {"errcode":0,"errmsg":"ok"}
...
Finished: SUCCESS
```

- 企业微信收到信息：

```text
【SUCCESS】day52-project1 #35
参数 PYTEST_ARGS：（留空 = 全量 19 条）
构建链接：http://localhost:8080/job/day52-project1/35/
```

## 四、通知进 Jenkinsfile：凭据 + post always

### 4.1 验证失败也能收到通知

| 步骤 | 填什么 | 预期 | 实际 |
| --- | --- | --- | --- |
| 1. Build with Parameters | PYTEST_ARGS = -k not_exist | pytest 输出 19 deselected、退出码 5 → 跑测试 stage 红 | `19 deselected in 0.04s`；`ERROR: script returned exit code 5`，跑测试 stage 红 |
| 2. 等构建结束 | — | Console 末尾 Finished: FAILURE；post always 照跑 → junit（allowEmptyResults 不报错）+ 通知发出 | Console 末尾 Finished: FAILURE，手机接受到通知 |
| 3. 看手机 | — | 收到 【FAILURE】day52-project1 #N | 通知见`a1` |
| 4. 再点一次 Build Now（参数留空） | — | 恢复 19 passed → 再收到【SUCCESS】 | 通知见`a2` |

**a1：**

```text
【FAILURE】day52-project1 #36
参数 PYTEST_ARGS：-k not_exist
构建链接：http://localhost:8080/job/day52-project1/36/
```

**a2：**

```text
【SUCCESS】day52-project1 #37
参数 PYTEST_ARGS：（留空 = 全量 19 条）
构建链接：http://localhost:8080/job/day52-project1/37/
```

### 4.2 三个边角

| 边角 | 现象 | 怎么办 |
| --- | --- | --- |
| 通知里的链接打不开 | BUILD_URL 是 `http://localhost:8080/...`（Jenkins 的 Jenkins URL 就是它） | 二选一：Manage Jenkins → System → Jenkins Location 改 Jenkins URL（服务器 47.119.188.156 的 8080 没开公网，改公网地址也打不开）；或消息里不写链接 / 写「要开 SSH 隧道」。今天不加处理，知道为什么 |
| 通知自己失败了 | 凭据 ID 拼错 / 企微网络不通 → notify.py 非 0 → post 报错 → 构建变红（即使测试全过） | 这是「通知坏了你能马上知道」；如果不希望它拖垮构建，可以用 catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') 包住通知（进阶，今天不做） |
| 为什么用凭据 | 把 URL 直接写进 Jenkinsfile 也能用 | Jenkinsfile 在 Git、仓库是公开的 → 谁都能看到 key、往你群里发消息；凭据加密存 + 日志打码 + 可轮换。写死 = 把口令贴公告栏 |

## 五、GitHub Actions

### 5.1 Jenkins VS GitHub Actions

| 方面 | Jenkins（自建） | GitHub Actions（托管） |
| --- | --- | --- |
| 机器 | 你的云服务器（2C2G） | GitHub 的 runner（ubuntu-latest，每次全新） |
| 配置放哪 | 仓库里的 Jenkinsfile + Jenkins job 页面里的配置（触发器/凭据） | 全部在仓库：.github/workflows/*.yml |
| 谁触发 | 你手点 / 定时 / Poll SCM | push / pull_request / schedule / 手动 |
| 通知/报告 | Test Result + 我们刚做的 webhook | 每步日志、job summary（要图表要另配） |
| 依赖内网 | ✅ 能连内网/自有环境 | ❌ 只能公网（访问不了你公司内网） |
| 费用 | 服务器要钱 | 公开仓库免费；私有仓库每月有免费分钟数 |

### 5.2 写一个 workflow

**每一段在干嘛：**

| 段 | 意思 | 对照 Jenkins |
| --- | --- | --- |
| name | workflow 名字（Actions 页面显示） | job 名 |
| `on: push: branches: [main] + paths` | 只有 push 到 main 且改了这些路径才触发 | Poll SCM 但能按路径过滤（Jenkins 的轮询会被 docs 提交触发） |
| `workflow_dispatch:` | Actions 页面出现 Run workflow 手动按钮 | Build Now |
| `jobs.test.runs-on: ubuntu-latest` | 用 GitHub 托管的 Ubuntu runner | 你的云服务器 |
| `defaults.run.working-directory: week06/project1` | 下面 run: 都在这个目录执行 | dir('week06/project1') |
| `actions/checkout@v4` | 把仓库拉到 runner 上 | SCM checkout |
| `actions/setup-python@v5 + python-version: "3.12"` | 装 Python 3.12 | python:3.12-slim 镜像 |
| `pip install -r requirements.txt` | 装依赖（runner 每次全新，没有缓存） | Dockerfile 的 RUN pip install |
| `python -m pytest` | 跑测试（pytest.ini 在 week06/project1 里生效） | docker run ... python -m pytest |

- 仓库根 .github/workflows/project1-tests.yml（和 week01…、AGENTS.md 并列）
- 关键段：`on: / jobs.test.runs-on / steps`

### 5.3 运行结果

```text
checkout / setup-python 绿 → 装依赖 绿 → 跑测试 绿，日志末尾出现 19 passed in 1.68s
```

- #1 run 绿、job test 10 秒、19 个测试用例通过，耗时 1.68 秒。1 warning 是 action 版本提示，不影响

## 六、今日 3 题

- Q122 | 企业微信群机器人为什么给一个 webhook URL 就能发消息？为什么这个 URL 不能写进 Jenkinsfile（要放 Jenkins 凭据）？ | URL 里的 key 标识哪个群机器人，往这个 URL POST JSON，企业微信就以该机器人身份往群里发消息——不需要登录，URL 本身就是口令；写进公开仓库的 Jenkinsfile = 谁都能拿它发消息 | 🔁 |
- Q123 | 通知为什么要放在 post { always { ... } } 里？currentBuild.currentResult 和 withEnv 在通知流程里各起什么作用？ | 因为放在 stage 里面会因为前面的 stage 失败导致没有执行，但是失败时的通知也很重要，所以放在 post { always { ... } } 里确保任何情况都会执行。currentBuild.currentResult 是本次构建的结果（SUCCESS / FAILURE / UNSTABLE / ABORTED）；withEnv 把它注入成环境变量 BUILD_RESULT，notify.py 才能读到。 | 🔁 |
- Q124 | GitHub Actions 的 workflow 放哪、谁执行、怎么触发？它和 Jenkins 的三个区别是什么？ | workflow 放仓库根 .github/workflows/，GitHub 执行，有 push 到 main 且改了这些路径才触发。区别：①机器：GitHub Actions 是 GitHub 的 runner，Jenkins 是云服务器。②配置：GitHub Actions 是 .github/workflows/*.yml，Jenkins 是 Jenkinsfile +  job 页面配置。③触发：GitHub Actions 是push 到 main 且路径匹配触发和`pull_request / schedule / workflow_dispatch`触发，Jenkins 是手动/定时/Poll SCM 触发。 | 🔁 |

> 还没搞懂：

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-22（Day 54）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. 某天 Jenkins 构建因为 `git fetch` 超时 FAILURE 了，手机上却没收到【FAILURE】——是通知脚本坏了还是别的原因？怎么确认？如果想让「Jenkins 没启动」的失败也通知，要另找什么办法？**

答：是因为没有进入流水线中，不会触发 post{always{}}。可以在 Jenkins 里点击失败的那个构建，查看 Console。可以使用外部的监控器，如果监控器检测到出现新的 #N，但是手机上没有收到通知，就知道是 Jenkins 没启动了。

判：✅ **对**。补两点：严格说是「**流水线没启动**」（Jenkins 本身在运行）；外部兜底是**监控/看门狗去查构建结果**（如定时查 Jenkins API 发现新的 FAILURE 就告警），不是靠「没收到通知」倒推。

**Q2. `post always` 里的 `notify.py` 如果因为企微网络故障返回非 0，这次构建（测试本身全部通过）最后会是什么结果？为什么？如果不想让通知失败影响构建结果，该怎么办？**

答：会导致 post 报错，构建失败。因为返回非 0 会被认为报错……post 里面报错会导致本来无论如何都生效的也失效了。

判：⚠️ 半对。结论对（**构建变 FAILURE**，即使测试全过）；但**漏了「怎么办」**：用 `catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE')`（或 try/catch）包住通知，让通知失败只留痕、不改构建结果。

**Q3. 你刚把 `.dockerignore` 加了一行 `ci/` 并 push —— 这次 push 会触发 GitHub Actions 吗？触发 Jenkins 吗？分别为什么？**

答：会触发 GitHub Actions 和 Jenkins。因为 .dockerignore 在 project1 目录下，push 会更改目录里的内容，会被 GitHub Actions 的 paths 检测到。因为有新的 commit，所以 Jenkins 也会被触发。

判：✅ **对**。`week06/project1/.dockerignore` 匹配 `week06/project1/**` → Actions 触发；Jenkins Poll SCM 只看 HEAD 变没变、不看路径 → 也触发。

**Q4. GitHub Actions 的 runner 是「每次全新」的 —— 这跟 Jenkins 用 Docker 镜像分层缓存 + workspace 持久化相比，对跑测试的速度和写法有什么影响？为什么 Actions 的 workflow 里每次都要 `pip install`？**

答：跑测试的速度 GitHub 会快一些。因为少了拉代码这个受网络波动影响较大的操作。因为 runner 是「每次全新」的，所以每次运行都要先下载依赖。

判：⚠️ 半对。「每次要装依赖」对；但「**少了拉代码**」不对 —— Actions 也有 `actions/checkout@v4` 拉代码。快的原因是 **runner 在 GitHub 云上、到 GitHub/PyPI 网络好**，且不用 `docker build` / 拉镜像；Jenkins 慢在服务器到 GitHub 的网络和 Docker 构建。写法影响：每次全新 → 必须重新装依赖（要复用得配 `actions/cache`）、不能用你服务器上的镜像/内网。

**Q5. 如果把 Jenkins 凭据 `wecom-webhook` 删了（或 ID 拼错），下一次构建会发生什么？你会怎么发现？还能收到通知吗？**

答：会出现无论测试通没通过，构建都会失败。明明出现了新的 #N，但是手机没有收到通知。不会，因为报错发生在 post 内部，所以不会产出通知。

判：✅ **对**。`withCredentials` 找不到凭据 → 抛错 → 构建 FAILURE（测试过不过都一样）；Console 里是 `Could not find credentials entry with ID 'wecom-webhook'`。发现只能靠 Jenkins 页面/外部监控 —— **「通知坏了不通知你」本身就是这个方案的边界**。

**本次问答总评**：**3 ✅ 2 ⚠️**（Q2 漏了 `catchError` 的解法；Q4 把「Actions 快」归因到「不拉代码」）。两条都记住：**通知失败要不要拖垮构建是个设计选择**；**Actions 的 checkout 一样是拉代码，快在云上网络好 + 不用 docker**。