# Day 51 ｜ Jenkins 安装 + pipeline 基础

> 日期：2026-12-18（周五）｜ 任务 #29 第 1/2 天
> 产出：`week08/day51/`

## 一、今天做成了什么

- 装 Java 21 + Jenkins → SSH 隧道解锁 / 推荐插件 / 管理员 → Freestyle、Pipeline hello 都跑通

## 二、装 Jenkins（Java 21 + apt 源 + 2026 新 key）

### 2.1 第一步：装 Java 21

**输入：**

```bash
apt-get update
apt-get install -y fontconfig openjdk-21-jre-headless
```

**验证：**

```bash
java -version
```

**输出：**

```text
openjdk version "21.0.13.1" 2026-11-17
OpenJDK Runtime Environment (build 21.0.13.1+2-1-22.04.1-Ubuntu)
OpenJDK 64-Bit Server VM (build 21.0.13.1+2-1-22.04.1-Ubuntu, mixed mode, sharing)
```

### 2.2 第二步：加 Jenkins 的 apt 源

**输入：**

```bash
mkdir -p /etc/apt/keyrings
wget -O /etc/apt/keyrings/jenkins-keyring.asc https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key
echo "deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" > /etc/apt/sources.list.d/jenkins.list
apt-get update
```

**输出：**

```text
Hit:1 http://mirrors.cloud.aliyuncs.com/ubuntu jammy InRelease
Hit:2 http://mirrors.cloud.aliyuncs.com/ubuntu jammy-updates InRelease
Hit:3 http://mirrors.cloud.aliyuncs.com/ubuntu jammy-backports InRelease
Hit:4 http://mirrors.cloud.aliyuncs.com/ubuntu jammy-security InRelease
Ign:5 https://pkg.jenkins.io/debian-stable binary/ InRelease
Get:6 https://pkg.jenkins.io/debian-stable binary/ Release [2,044 B]
Get:7 https://pkg.jenkins.io/debian-stable binary/ Release.gpg [833 B]
Get:8 https://pkg.jenkins.io/debian-stable binary/ Packages [32.2 kB]
Fetched 35.1 kB in 1s (55.8 kB/s)
Reading package lists... Done
```

### 2.3 第三步：装 Jenkins 并启动

**安装并启动：**

```bash
apt-get install -y jenkins
systemctl status jenkins --no-pager
```

**输出：**

```text
● jenkins.service - Jenkins Continuous Integration Server
     Loaded: loaded (/lib/systemd/system/jenkins.service; enabled; vendor preset: enabled)
     Active: active (running) since Fri 2026-12-18 10:59:20 CST; 42s ago
···
```

- 起不来先看日志：journalctl -u jenkins -n 80 --no-pager （最常见：Java 没装 / 内存不够 / 端口被占）

**检查这个服务是否真的能访问：**

```bash
ss -ltnp | grep 8080
curl -sI http://127.0.0.1:8080/login | head -3
```

**输出：**

```text
HTTP/1.1 200 OK
Server: Jetty(12.1.14)
Date: Fri, 18 Dec 2026 03:02:47 GMT
```

## 三、初始化：解锁 / 插件 / 管理员

### 3.1 打开 Jenkins 页面

1. 在本机终端输入`ssh -N -L 8080:127.0.0.1:8080 qa`，并保持开启状态
2. 浏览器打开 `http://localhost:8080`
3. 如果本机 8080 被占：换个本地端口 `ssh -N -L 18080:127.0.0.1:8080 qa` → 浏览器 `http://localhost:18080`。

- -N = 不执行远程命令（只做转发）；-L 本地端口:目标地址:目标端口 = 把你 Windows 的 8080 转到服务器 127.0.0.1 的 8080。 第一个 8080 是本机（你的 Windows），第二个 8080 是云服务器的。
- 阿里云安全组只开了 80/22 → 公网打不开 8080；SSH 隧道不用改安全组

### 3.2 解锁密码

- 在服务器上输入`cat /var/lib/jenkins/secrets/initialAdminPassword`
- 把输出粘贴到页面后继续

### 3.3 安装插件

- 选 「安装推荐的插件」（Install suggested plugins）
- 有失败项就点重试（或先跳过，后面在「管理 Jenkins → 插件」里补）
- 结果：插件一个个变成 ✅，最后出现「创建第一个管理员用户」。
- 推荐插件从 `updates.jenkins.io` 下，国内慢（bouncycastle-api 7 MB ≈ 10 KB/s）
- 看 ls -l /var/lib/jenkins/plugins/*.tmp：在涨 = 在下载，别刷新/别重启；失败点重试
- 实在卡死 → 重启 jenkins 选「选择插件来安装」只装 Pipeline / Git

### 3.4 创建管理员 + 实例地址

- 设置用户名和密码
- 实例地址用`http://localhost:8080/`

## 四、第一个任务：Freestyle

### 4.1 新建 Freestyle 任务

1. Jenkins 首页点击`新建 Item`（或「新建任务」）
2. 名字为 day51-hello
3. 类型 `Freestyle project`
4. 确定（OK）

### 4.2 配一个构建步骤

1. 点击 `Build Steps`
2. 点击「添加构建步骤」
3. 选择`执行shell`

**输入：**

```bash
echo "hello from Jenkins"
whoami
pwd
java -version 2>&1 | head -1
docker --version
```

### 4.3 运行 Freestyle

1. 点 Build Now
2. 点左侧构建历史出现的 #1
3. Console Output

**输出：**

```text
Started by user 侯振昊

Running as SYSTEM
Building in workspace /var/lib/jenkins/workspace/day51-hello
[day51-hello] $ /bin/sh -xe /tmp/jenkins13613580268409162789.sh
+ echo hello from Jenkins
hello from Jenkins
+ whoami
jenkins
+ pwd
/var/lib/jenkins/workspace/day51-hello
+ head -1
+ java -version
openjdk version "21.0.13.1" 2026-11-17
+ docker --version
Docker version 29.1.3, build 29.1.3-0ubuntu3~22.04.2
Finished: SUCCESS
```

**四个词：**

| 词 | 是什么 |
| --- | --- |
| Job（任务） | 一份任务定义（叫什么、怎么跑） |
| Build（构建） | 点一次「Build Now」= 一次构建（#1、#2…） |
| Workspace（工作区） | 这个任务的目录：/var/lib/jenkins/workspace/<job 名> |
| Console Output | 这次构建的完整日志（排错第一看它） |

## 五、Pipeline 基础：Jenkinsfile

### 5.1 新建 Pipeline 任务

1. 新建 Item
2. 名字 day51-pipeline
3. 类型 Pipeline

### 5.2 Pipeline 配置

- 选择 `Pipeline script`

**输入：**

```text
pipeline {
    agent any
    stages {
        stage('Hello') {
            steps {
                sh 'echo "hello from pipeline"'
                sh 'whoami && pwd'
            }
        }
        stage('版本') {
            steps {
                sh 'java -version 2>&1 | head -1'
            }
        }
    }
}
```

**六个关键词：**

| 词 | 管什么 | 一句话 |
| --- | --- | --- |
| pipeline { } | 整条流水线 | 声明式 Pipeline 的外壳 |
| agent any | 在哪跑 | 任意可用节点（现在只有 built-in 节点） |
| stages { } | 所有阶段 | 里面一个个 stage |
| stage('名字') | 一个阶段 | Stage View 上一个方块 |
| steps { } | 阶段里干什么 | 具体命令（sh、echo …） |
| sh '命令' | 在 shell 里跑 | Linux /bin/sh，不是 Git Bash，不是 PowerShell |

- sh 是 jenkins 用户、在 workspace 里跑（Console 的 whoami / pwd 已经给了证据）
- 每个 sh 是新的 shell，cd 不会带到下一个

### 5.3 运行 Pipeline

1. 点 Build Now
2. 点左侧构建历史出现的 #1
3. Console Output

**输出：**

```text
Started by user 侯振昊

[Pipeline] Start of Pipeline
[Pipeline] node
Running on Jenkins
 in /var/lib/jenkins/workspace/day51-pipeline
[Pipeline] {
[Pipeline] stage
[Pipeline] { (Hello)
[Pipeline] sh
+ echo hello from pipeline
hello from pipeline
[Pipeline] sh
+ whoami
jenkins
+ pwd
/var/lib/jenkins/workspace/day51-pipeline
[Pipeline] }
[Pipeline] // stage
[Pipeline] stage
[Pipeline] { (版本)
[Pipeline] sh
+ java -version
+ head -1
openjdk version "21.0.13.1" 2026-11-17
[Pipeline] }
[Pipeline] // stage
[Pipeline] }
[Pipeline] // node
[Pipeline] End of Pipeline
Finished: SUCCESS
```

### 5.4 Freestyle vs Pipeline

| 区别 | Freestyle | Pipeline |
| --- | --- | --- |
| 配置在哪 | 点 Jenkins 网页配 | 写进 Jenkinsfile（一段代码） |
| 能进 Git 吗 | 不能（配置存在 Jenkins 数据库里） | 能 —— 跟代码一起版本化 |
| 复杂流程 | 点起来很乱 | 阶段清晰（stages） |
| 团队 / 复用 | 难 | 易 |

## 六、今日 3 题

- Q113 | Jenkins 服务 active、8080 也在监听，但浏览器打不开 —— 可能是什么原因？怎么解决（至少两种办法）？ | 访问路径：阿里云安全组没开 8080，所以 Windows 浏览器访问 `http://公网IP:8080`不通。两种办法：① SSH 隧道 ssh -N -L 8080:127.0.0.1:8080 qa + 浏览器 `http://localhost:8080`（推荐）；② 阿里云控制台开安全组 8080（不推荐长期暴露）。 | ⬜ |
- Q114 | ssh -N -L 8080:127.0.0.1:8080 qa 里两个 8080 分别是谁的端口？-N 是什么？ | 前面的是本地端口，后面的是目标端口。-N是不执行远程命令 | ✅ |
- Q115 | Freestyle 和 Pipeline 的区别？为什么 Pipeline 的配置能进 Git？ | Freestyle 的配置是在 UI 界面点，Pipeline 的配置是写在代码里。因为 Pipeline 的配置是写在代码里，可以放进文件被上传到 Git | ✅ |

> 还没搞懂：

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-18（Day 51）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. Jenkins 服务 `active`、`ss` 看到 8080 在 LISTEN，但你在 Windows 浏览器打开 `http://<服务器公网IP>:8080` 打不开 —— 为什么？给出两种解决办法，各自代价是什么？**

答：服务器8080端口没有打开。第一种：用 ssh -N -L 8080:127.0.0.1:8080 qa开隧道，不需要动安全组，代价是运行这条命令是终端不能关闭。第二种：打开服务器8080端口，代价是服务器可能被攻击

判：✅ **对**。原因 = 阿里云安全组没放行 8080（Jenkins 在服务器上确实在听）；隧道（推荐，只自己能用）/ 开安全组（暴露公网，要设强密码）两条路都对。

**Q2. 明天 pipeline 里写 `sh 'docker run --rm project1-tests:day50'` —— 最可能先撞到什么错？为什么？怎么解决？（提示：看你今天 Console 里 `whoami` 的输出）**

答：不知道

判：❌ **没答出**。你今天的 Console 里 `whoami` = `jenkins` —— Jenkins 用 **jenkins 用户**跑命令，而它现在不在 `docker` 组（`id jenkins` 只有 `jenkins`）→ 访问 `/var/run/docker.sock` 会 `permission denied`。
解决：`usermod -aG docker jenkins && systemctl restart jenkins`。

**Q3. `stage('A')` 的 `sh` 里执行 `cd /some/dir`，然后 `stage('B')` 里直接 `pwd` —— 会在哪个目录？为什么？写 pipeline 时怎么让后面命令待在同一个目录？**

答：会在运行目录下，因为每个sh都是新进程，cd不能影响到别的sh。不清楚，我想到的办法是把cd和命令用&&连接起来，但是这样sh里的命令会太冗长

判：✅ **对**（后一半差一点）。`cd` 不跨 `sh` → 下个 `sh` 的 `pwd` 是 **workspace 根目录** `/var/lib/jenkins/workspace/<job>`。
你的办法 `cd xxx && 命令` 可行；更省事的写法：用 `dir('repo/week06/project1') { sh 'docker build ...' }` 把目录包起来（块里所有 `sh` 都在那个目录），或一个 `sh '''cd xxx\n命令1\n命令2'''` 多行写在一段里。

**Q4. 装推荐插件时卡在某个插件转圈 3 分钟 —— 你怎么判断它是「卡死」还是「在慢慢下」？在不刷新/不重启的前提下你能做什么？**

答：运行ls -l /var/lib/jenkins/plugins/*.tmp，如果数量在增加就是在下载，不增加就是卡死。先停止，下载必须插件，剩下的进入UI界面之后下载

判：⚠️ 半对。思路对（看 `.tmp`），但**要看的是文件大小在涨，不是文件数量** —— 一个插件下载时 `.tmp` 永远只有 1 个文件，大小从 7.14MB → 7.59MB 说明在慢慢下（今早真实情况：约 10KB/s）。「先停止」要说清怎么停：**`systemctl restart jenkins`**（不是刷新浏览器，刷新不取消安装）；然后重开向导选「选择插件来安装」只勾 Pipeline / Git。

**Q5. `sh` 里的命令返回非 0（比如 `exit 1`）会发生什么？如果某个 stage 刻意 `exit 1`，后面的 stage 还会执行吗？**

答：返回非0会报错，不会，如果有一个stage报错，整个都会停止

判：✅ **对**。`sh` 非 0 → stage 失败 → 构建 `Finished: FAILURE` → 后面的 stage 默认不再执行（`post { failure {} }` 仍会跑，明天的加练会验证）。
