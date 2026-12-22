# Day 52 ｜ Jenkins pipeline 打通：从 Git 读 Jenkinsfile，用 Docker 跑测试

**Jenkinsfile 进 Git，Jenkins 从 Git 读它 —— 改流水线就是改文件 + push，跟改代码一样。**

## 产物

| 文件 / 位置 | 作用 |
|---|---|
| `week06/project1/Jenkinsfile` | 项目 1 流水线：`构建镜像`（`dir('week06/project1')` → `docker build`）→ `跑测试`（`docker run --rm` → 19 passed）→ `出结果` → `post` 成功/失败 |
| `week08/day52/01-Jenkinsfile流水线笔记.md` | 251 行：docker 组 / Jenkinsfile / Pipeline script from SCM / 改 Git = 改流水线 / 今日 3 题 / 今日问答 5 题 |
| 服务器 job `day52-project1`（Pipeline） | Definition = **Pipeline script from SCM**：Repo URL / `*/main` / Script Path `week06/project1/Jenkinsfile` |

## 实测结果

| 动作 | 结果 |
|---|---|
| `usermod -aG docker jenkins` + `systemctl restart jenkins` | `id jenkins` → groups 含 `121(docker)`；`sudo -u jenkins docker ps` 列得出容器 |
| Build #1 | FAILURE：`GnuTLS recv error (-110)`（GitHub TLS 被断）→ 重试即可 |
| **Build #2** | `Checking out Revision fd0a87f (origin/main)` → `19 passed in 19.74s` → `构建成功` → `Finished: SUCCESS` |
| Build #3/#4（加 `演示失败` stage `sh 'exit 1'`） | FAILURE：Pipeline Overview 出现新红 stage、`post: 构建失败`、`script returned exit code 1` |
| **Build #5**（删掉演示失败） | `Finished: SUCCESS` 全绿 |

## 怎么跑

```bash
# 本地：改 Jenkinsfile → 提交 → push
cd /d/work/qa-learning
git add week06/project1/Jenkinsfile
git commit -m "ci: ..."
git push

# 访问 Jenkins（SSH 隧道，窗口别关）→ 浏览器 http://localhost:8080
ssh -N -L 8080:127.0.0.1:8080 qa
# job day52-project1 → Build Now → Pipeline Overview / Console Output
```

## 今天踩的坑

- **jenkins 用户不在 docker 组** → `docker --version` 能过（只问客户端），`docker ps/run` 报 `permission denied ... docker.sock`（`root:docker`、`rw-rw----`）
- **加组之后必须 `systemctl restart jenkins`** —— 跑着的进程还拿着旧的组列表
- **`Branches to build` 默认是 `*/master`** → 要改 `*/main`；**`Script Path`** 要写 `week06/project1/Jenkinsfile`
- **GitHub 偶发 `GnuTLS recv error (-110)`**（TLS 连接被断）→ 看 `stderr: fatal: unable to access ...` 那行；重试 Build 即可，不用改配置
- **改流水线 = 改仓库里的 Jenkinsfile + push + Build**（SCM 模式下网页没有脚本框）
- **`dir('week06/project1')` 是给 `docker build .` 用的**（`.` = 当前目录）；`docker run` 不受 cwd 影响
- **Jenkinsfile 跟项目走** → 放 `week06/project1/`（AGENTS §一）

## 判据验收（重排表 #29 第 2/2 天）

| 判据 | 结果 |
|---|---|
| jenkins 用户 docker 权限 | ✅ |
| Jenkinsfile 进仓库 | ✅ `week06/project1/Jenkinsfile` |
| **流水线从 Git 读 Jenkinsfile 跑通** | ✅ `19 passed`，全绿 |
| 改 Jenkinsfile 生效（演示失败红） | ✅ #3/#4 FAILURE → #5 SUCCESS |
| 今日 3 题（Q116–Q118） | ✅ 题库已同步 |
| 今日问答 5 题 | ✅ **2 对 3 半对**（Q2 / Q4 / Q5 ⚠️） |

## 加练（12/21 周一早上做；12/20 周日休息）

给 Jenkinsfile 加一个 `环境变量` stage，打印 `$BUILD_NUMBER` / `$JOB_NAME` / `$WORKSPACE` + `env | sort | head -20`（见 Day52 手册 §12）：

- [x] Console 看到 `构建号=…`、`任务名=day52-project1`、`工作区=/var/lib/jenkins/workspace/day52-project1`（12/21 实测：commit `1ec270e` → Build #6：`构建号=6` / `任务名=day52-project1` / `工作区=/var/lib/jenkins/workspace/day52-project1`）
- [x] 能说出 `$BUILD_NUMBER` / `$WORKSPACE` 怎么变成环境变量（Jenkins 跑 `sh` 前把构建上下文注入成环境变量，`sh` 里 `$VAR` 取）

## 明天（12/20 周日休息 → 12/21 周一 Day 53）

**项目 1 接入 Jenkins + 定时构建（#30）** —— Build periodically / Poll SCM；12/21 早上先做加练。
