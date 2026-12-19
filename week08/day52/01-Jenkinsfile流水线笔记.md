# Day 52 ｜ Jenkins pipeline 打通：从 Git 读 Jenkinsfile，用 Docker 跑测试

> 日期：2026-12-19（周六）｜ 任务 #29 第 2/2 天
> 产出：`week06/project1/Jenkinsfile` + `week08/day52/`

## 一、今天做成了什么

- 给 jenkins 用户加了 docker 权限；并跑通了一条从 Git 拉代码 → 构建镜像 → 跑测试 → 出结果的流水线

## 二、给 jenkins 用户 docker 权限

- `/var/run/docker.sock` 是 root:docker、权限 `rw-rw----`
- 只有 root 和 docker 组能连
- enkins 用户不在会报 `permission denied`

**进入云服务器：**

```bash
ssh qa
```

**加组+重启：**

```bash
usermod -aG docker jenkins
systemctl restart jenkins
```

**验证docker的组内是否有Jenkins：**

```bash
id jenkins
```

**输出：**

```text
uid=116(jenkins) gid=122(jenkins) groups=122(jenkins),121(docker)
```

**验证jenkins 用户能否查询容器：**

```bash
sudo -u jenkins docker ps
```

**输出：**

```text
CONTAINER ID   IMAGE            COMMAND                  CREATED        STATUS                  PORTS                                         NAMES
af2786963670   nginx:alpine     "/docker-entrypoint.…"   25 hours ago   Up 25 hours             0.0.0.0:8084->80/tcp, [::]:8084->80/tcp       day49-web-1
bd22ece7e4d7   day49-app        "python app.py"          25 hours ago   Up 25 hours (healthy)   8000/tcp                                      day49-app-1
c67cb9266189   nginx:alpine     "/docker-entrypoint.…"   2 days ago     Up 2 days               0.0.0.0:8082->80/tcp, [::]:8082->80/tcp       site
67406b3bd253   ping-app:day49   "python app.py"          2 days ago     Up 2 days               0.0.0.0:8081->8000/tcp, [::]:8081->8000/tcp   ping2
```

## 三、Jenkinsfile：放在仓库里

### 3.1 新建 week06/project1/Jenkinsfile

```text
pipeline {
    agent any

    stages {
        stage('构建镜像') {
            steps {
                dir('week06/project1') {
                    sh 'docker build -t project1-tests:jenkins .'
                }
            }
        }
        stage('跑测试') {
            steps {
                sh 'docker run --rm project1-tests:jenkins'
            }
        }
        stage('出结果') {
            steps {
                echo '测试完成：19 passed 看 Console Output'
            }
        }
    }

    post {
        success { echo '构建成功' }
        failure { echo '构建失败' }
    }
}
```

**每一段的含义：**

| 行 | 说明 |
| --- | --- |
| agent any | 在这台 Jenkins（built-in 节点）上跑 |
| stage('构建镜像') + dir('week06/project1') | 进到仓库里的项目 1 目录，再 docker build —— . 才是那个目录的 Dockerfile |
| sh 'docker build -t project1-tests:jenkins .' | 用 Day 50 的 Dockerfile 构建镜像（依赖层有缓存，很快） |
| stage('跑测试') | docker run --rm project1-tests:jenkins → pytest 在容器里跑 19 条 |
| stage('出结果') | 现在只是 echo；真正出报告（JUnit / Allure）是后面的事 |
| post { success / failure } | 收尾：成功 / 失败各自打一句 |

- Pipeline script from SCM 模式下，Jenkins 先 clone 仓库、再读 Jenkinsfile（第 4 章），所以代码已经在 workspace 里了，不用自己写"拉代码"的 `stage` 。
- Jenkinsfile 跟项目走 → 所以 Script Path 要写 `week06/project1/Jenkinsfile`

### 3.2 提交 + 推上去

```bash
git add week06/project1/Jenkinsfile
git commit -m "ci: 项目 1 Jenkinsfile —— 从 SCM 读，docker build + docker run pytest"
git push
```

## 四、Pipeline script from SCM 跑通

### 4.1 新建 Pipeline 任务

1. 新建 Item
2. 名字 day52-project1
3. 类型 Pipeline

### 4.2 Pipeline 区配置

| 配置项 | 填什么 |
| --- | --- |
| Definition(定义) | 选 Pipeline script from SCM（不是 Pipeline script） |
| SCM | Git |
| Repository URL | `https://github.com/hzh12345332/qa-learning.git` |
| Branches to build | `*/main`（默认是`*/master` —— 要改！） |
| Script Path(脚本路径) | week06/project1/Jenkinsfile（默认只找根目录的 Jenkinsfile） |
| 其余 | 默认即可（不用填凭证 —— 仓库是公开的） |

### 4.3 构建

**输出：**

```text
Started by user 侯振昊
...
Fetching changes from the remote Git repository
 > git fetch --tags --force --progress -- https://github.com/hzh12345332/qa-learning.git +refs/heads/*:refs/remotes/origin/*
Checking out Revision fd0a87f3da36a0bf8b93b4dd637747792159b4e9 (refs/remotes/origin/main)
Commit message: "ci: 项目 1 Jenkinsfile —— 从 SCM 读，docker build + docker run pytest"
...
Running in /var/lib/jenkins/workspace/day52-project1/week06/project1
+ docker build -t project1-tests:jenkins .
...（中间十几行 build 细节省略）
#10 naming to docker.io/library/project1-tests:jenkins done
...
+ docker run --rm project1-tests:jenkins
...................                                                      [100%]
19 passed in 19.74s
...
测试完成：19 passed 看 Console Output
...
构建成功
Finished: SUCCESS
```

| 段 | 证明什么 |
| --- | --- |
| `Fetching changes ...` / `Checking out Revision fd0a87f... (refs/remotes/origin/main)` / `Commit message: ...` | Jenkins 从 Git 拉取了代码（而且拉到的是 main 上的 fd0a87f） |
| `Running in .../workspace/day52-project1/week06/project1` | `dir('week06/project1')` 生效 |
| `+ docker build -t project1-tests:jenkins .` | 执行了 Jenkinsfile 里的构建 |
| `+ docker run --rm project1-tests:jenkins + 19 passed in 19.74s` | 容器里真正跑出了 19 条用例 |
| 测试完成：... | 出结果 stage 的 echo |
| 构建成功 / Finished: SUCCESS | post.success 跑了 + 构建成功 |

### 4.4 如果失败，先看这五处

| 现象 | 先查 |
| --- | --- |
| `permission denied ... docker.sock` | B1 没做完：docker 组 / 没 restart Jenkins |
| `Couldn't find any revision to build` / 找不到分支 | Branches to build 忘了改成 */main |
| `.../Jenkinsfile not found` | Script Path 没改成 `week06/project1/Jenkinsfile` |
| clone 超时 / git fetch 失败 | GitHub 偶发慢 —— 再点一次 Build Now（实测 clone ~2 秒） |
| docker build 找不到 Dockerfile | 没写 dir('week06/project1')，. 变成了仓库根 |

- #1 失败（GnuTLS）→ 重试 #2 成功
- 今日自身遇到：`Checkout SCM` 标红，构建失败
- 检查：`Console` 里有 `stderr: fatal: unable to access '...': GnuTLS recv error (-110):` 表示是TLS 连接被对端异常中断，判断为从 GitHub 拉取时遇到的网络波动
- 解决方法：再次点击 Build。
- 结果：构建成功

## 五、改 Git = 改流水线（失败定位）

**验证Jenkins 读的是仓库里的 Jenkinsfile：**

```text
        stage('出结果') {
            steps {
                echo '测试完成：19 passed 看 Console Output'
            }
        }
        stage('演示失败') {
            steps {
                sh 'exit 1'
            }
        }
```

- 修改完提交后，再次点击 Build 进行构建
- Pipeline Overview 多了 演示失败 这个 stage 且是红的，说明 Jenkins 读的是仓库里的 Jenkinsfile
- Console 里 + exit 1 → ERROR: script returned exit code 1 → post: 构建失败 → Finished: FAILURE

> 验证结束，已经将 `stage('演示失败')` 删除
> commit ffbaace、后 Build 结果全绿 ✅。

## 六、今日 3 题

- Q116 | 为什么 usermod -aG docker jenkins 之后必须 systemctl restart jenkins 才生效？ | usermod 改的是用户组数据库，现在的 jenkins 还在拿着旧的用户组运行，重启才可以使用新用户组。 | ✅ |
- Q117 | Pipeline script from SCM 里 Jenkins 怎么拿到 week06/project1/Jenkinsfile？workspace 里为什么已经有整个仓库？ | 把 project1 上传到 Git之后，再在 Script Path 设置地址。因为 Jenkins 先 clone 仓库、再读 Jenkinsfile | ✅ |
- Q118 | Jenkinsfile 里为什么需要 dir('week06/project1') { ... }？不写会在哪个目录跑？ | 因为 `docker build ... .` 的 `.` 是当前目录 —— 不 dir 的话 . 是 workspace 根，根目录没有 Dockerfile → build 失败。不写会跑在 `/var/lib/jenkins/workspace/day52-project1` | 🔁 |

> 还没搞懂：

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-19（Day 52）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. `dir('week06/project1') { ... }` 是为了下面哪一步？不写它，`docker build ... .` 会在哪个目录找 Dockerfile？`docker run` 那步受当前目录影响吗？**

答：是为了docker build，docker build会在当前目录里找Dockerfile。不写 docker build会在/var/lib/jenkins/workspace/day52-project1里找。不会，因为dir('week06/project1') { ... }只影响{}里面的sh，docker run不在里面

判：✅ **对**。`dir` 只影响块内；`docker build .` 的 `.` 是当前目录；`docker run` 不看宿主 cwd（代码/依赖在镜像 `/app` 里）。

**Q2. 为什么加 docker 组之前，jenkins 用户 `docker --version` 能过、`docker ps` 却会 `permission denied`？**

答：docker --version是终端在运行，只是查询当前系统中docker的版本。docker ps是需要运行docker进行查询的，如果没有权限就会报错

判：⚠️ 半对。方向对，但差关键一句：`docker --version` 只问**客户端程序**（不连 daemon）；`docker ps` 要连 **`/var/run/docker.sock`**（`root:docker`、`rw-rw----`）→ jenkins 不在 docker 组 → `permission denied`。

**Q3. `Pipeline script from SCM` 模式下，Jenkins 在什么时候 clone 仓库、什么时候读 Jenkinsfile？如果 `Script Path` 写成随便一个不存在的路径会发生什么？**

答：Jenkins 先 clone 仓库再读Jenkinsfile。会报错，具体报什么错我不清楚，我认为是 cannot find

判：✅ **对**。顺序对；报错确实类似「找不到该路径的文件」（Jenkins 在 checkout 后的 workspace 里找不到 `Script Path` 指向的 Jenkinsfile）。

**Q4. 你遇到 `GnuTLS recv error (-110)` 后重试成功 —— 怎么判断这是网络问题而不是配置问题？会先看 Console 里的哪几行？**

答：先看 Console里的ERROR行，其中的ERROR: Maximum checkout retry attempts reached, aborting，告诉我重试到最大次数，所以中止了

判：⚠️ 半对。`Maximum checkout retry attempts reached` 只是「重试用完了」的结论行，不能区分网络 vs 配置；真正的关键行是它上面的 `stderr: fatal: unable to access '...': GnuTLS recv error (-110): The TLS connection was non-properly terminated` —— 提到 TLS/网络才是网络问题；配置错会是 `Couldn't find any revision to build` / `not found` 这类。

**Q5. 既然 Jenkinsfile 在仓库里，那「改流水线」的整套动作是什么？如果直接改 Jenkins 网页上的配置（SCM 模式下）会怎样？**

答：先在本地改命令，再提交到仓库，最后在 Jenkins 网页上重新构建。要么没有改变，要么报错，因为SCM 模式下的Jenkins 网页没有任何操作命令。

判：⚠️ 半对。改流水线 = 改仓库里的 Jenkinsfile + commit + push + Build ✓。但**网页不是「没有任何可改」**：流水线脚本的内容源头在 Git（SCM 模式下没有脚本框可改），但 job 的 **SCM 配置（Repository URL / 分支 / Script Path）、触发器等仍然能在网页改并且生效**。