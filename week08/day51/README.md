# Day 51 ｜ Jenkins 安装 + pipeline 基础

**Jenkins 不是「更高级的脚本」—— 它是把「拉代码 → 跑测试 → 出结果」写成一条可重复执行的流水线，并替你做。**

## 产物

| 文件 / 位置 | 作用 |
|---|---|
| `week08/day51/01-Jenkins安装与Pipeline笔记.md` | 331 行：Java 21 + Jenkins 安装 / SSH 隧道解锁 / Freestyle / Pipeline / 今日 3 题 / 今日问答 5 题 |
| 服务器 Jenkins **2.580.3** | `systemctl status jenkins` → active；`curl :8080/login` → 200；94 个插件 |
| 服务器 Job `day51-hello`（Freestyle） | Console 输出 `hello from Jenkins`；`whoami` = jenkins |
| 服务器 Job `day51-pipeline`（Pipeline） | 两个 stage（`Hello` / `版本`）全绿 |

> 今天没有新文件进仓库（除了笔记）；Jenkins 本身装在服务器 `/var/lib/jenkins/`。

## 实测结果

| 动作 | 结果 |
|---|---|
| `java -version` | `openjdk 21.0.13.1` |
| `systemctl status jenkins` | `active (running)` |
| `curl -sI http://127.0.0.1:8080/login` | `HTTP/1.1 200 OK`（`X-Jenkins: 2.580.3`） |
| SSH 隧道 + 浏览器 | 进到首页，建了管理员 |
| `day51-hello` | `Finished: SUCCESS`，workspace = `/var/lib/jenkins/workspace/day51-hello` |
| `day51-pipeline` | `Finished: SUCCESS`，Stage View 两个方块绿 |

## 怎么跑 / 怎么访问

```bash
# 访问 Jenkins（开一个 Git Bash 窗口，别关）——安全组 8080 没开，用隧道
ssh -N -L 8080:127.0.0.1:8080 qa
# 浏览器 → http://localhost:8080
# 本机 8080 被占 → ssh -N -L 18080:127.0.0.1:8080 qa → http://localhost:18080
```

安装/初始化的完整命令见笔记 §二、§三；Pipeline 脚本见笔记 §5.2。

## 今天踩的坑

- **Java 要自己装** —— apt 的 `jenkins` 包 `Depends` 里没有 java（`openjdk-21-jre-headless`）
- **2026 的签名 key 叫 `jenkins.io-2026.key`**（旧教程的 `jenkins.io-2023.key` 已换）；源地址以 **`binary/`** 结尾
- **安全组 8080 没开** → 浏览器直接开公网 IP:8080 打不开 → 用 SSH 隧道 `-N -L`（不用改安全组）
- **推荐插件下载慢**（bouncycastle-api 7MB ≈ 10 KB/s）：看 `ls -l /var/lib/jenkins/plugins/*.tmp` 的**大小**是否在涨；别刷新/别重启；真卡死 → `systemctl restart jenkins` 后选「选择插件来安装」只装 Pipeline / Git
- **`sh` 是 jenkins 用户、在 workspace 里跑**（`whoami`/`pwd` 的 Console 输出就是证据）
- **每个 `sh` 都是新 shell，`cd` 不会带到下一个** → `cd xxx && 命令` / `dir('xxx') { sh ... }`
- **`sh` 返回非 0** → stage 失败 → 构建失败（后面的 stage 默认不跑）

## 判据验收（重排表 #29 第 1/2 天，困难）

| 判据 | 结果 |
|---|---|
| Java 21 + Jenkins 安装 | ✅ 2.580.3 |
| Jenkins `active` + 8080 200 | ✅ |
| 初始化（解锁 / 推荐插件 / 管理员） | ✅ 94 插件 |
| Freestyle `day51-hello` 成功 | ✅ |
| **Pipeline `day51-pipeline` 两个 stage 绿** | ✅ |
| 今日 3 题（Q113–Q115） | ✅ |
| 今日问答 5 题 | ✅ **3 对 1 半对 1 错**（Q2 未答出 docker 组；Q4 半对） |

## 加练（12/19 早上做）

**给 `day51-pipeline` 加 `post` 段，并故意让一个 stage 失败**（见 Day51 手册 §12）：

- [x] Script 加 `post { success { echo '...' } failure { echo '...' } }`，加一个 `stage('故意失败') { steps { sh 'exit 1' } }`
- [x] 构建 → 第二个 stage 变红 + Console 出现 `post: 构建失败`
- [x] 删掉故意失败的 stage 再构建 → 变绿 + `post: 构建成功`
- [x] 能说出 `sh 'exit 1'` 为什么让整条构建失败

> **实测（12/19 早上）**：加 `stage('故意失败')` 后构建 → Pipeline Overview 里 `故意失败` 红、`Post Actions` 绿；Console 有 `post: 构建失败`、`script returned exit code 1`、`Finished: FAILURE`。删掉后重新构建 → `Post Actions` 绿、`post: 构建成功`。`sh` 非 0 → stage 失败 → 后面的 stage 不跑，但 **post 仍执行**。

## 明天（12/19 周六，Day 52）

**Jenkins pipeline 打通（#29 第 2/2 天）** —— 拉代码 → 跑测试 → 出结果 的真实流水线。
⚠️ 写 `docker run` 之前先 `usermod -aG docker jenkins && systemctl restart jenkins`（Q2 没答出的坑）。
12/20 周日休息 → 12/21 周一 #30 项目 1 接入 Jenkins + 定时构建。
