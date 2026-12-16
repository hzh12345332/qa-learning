# Day 49 ｜ Docker 基础：镜像 / 容器 / 数据卷

> 日期：2026-12-16（周三）｜ 任务 #27 第 1/2 天
> 产出：`week08/day49/app.py` + `Dockerfile`

## 一、今天做成了什么

- 把「运行环境 + 依赖 + 代码」打成镜像，在任何装了 Docker 的机器上 docker run 出容器 —— 环境跟着代码走。

## 二、第一个服务容器：nginx

### 2.1 前置

**登录服务器：**

```bash
ssh qa
whoami          # root
head -2 /etc/os-release
```

**装 Docker Engine：**

```bash
apt-get update
apt-get install -y docker.io docker-compose-v2
docker --version
docker compose version
```

**期望输出：**

```text
Docker version 29.1.3, build ...
Docker Compose version v2.40.3
```

**实际输出：**

```text
Docker version 29.1.3, build 29.1.3-0ubuntu3~22.04.2
Docker Compose version 2.40.3+ds1-0ubuntu1~22.04.1
```

### 2.2 配镜像加速

**输入：**

```bash
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "registry-mirrors": ["https://docker.m.daocloud.io"]
}
EOF
systemctl restart docker
docker info | grep -A1 "Registry Mirrors"
```

**输出：**

```text
 Registry Mirrors:
  https://docker.m.daocloud.io/
```

### 2.3 验证：hello-world

**输入：**

```bash
docker run hello-world
```

**输出：**

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
...
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

### 2.4 创建第一个服务容器：nginx

- 创建：

```bash
docker run -d --name web -p 8081:80 nginx:alpine
```

| 参数 | 意思 |
| --- | --- |
| -d | 后台运行（detached）—— 不占你的终端 |
| --name web | 容器名字（不写会随机给一个） |
| -p 8081:80 | 宿主机 8081 → 容器 80（左边是外面的端口，右边是容器里 nginx 监听的端口） |
| nginx:alpine | 镜像名:标签（标签不写 = :latest） |

**检查容器是否存在：**

```bash
docker ps
```

**输出：**

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED          STATUS          PORTS                                     NAMES
8be99707d323   nginx:alpine   "/docker-entrypoint.…"   29 seconds ago   Up 29 seconds   0.0.0.0:8081->80/tcp, [::]:8081->80/tcp   web
```

**检查这个服务是否真的能访问：**

```bash
curl -s http://127.0.0.1:8081 | head -5
```

**输出：**

```text
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<style>
```

**进入容器：**

```bash
docker logs web
docker exec -it web sh
```

- `docker exec -it` = 在运行中的容器里开一个 shell；exit 出来容器不会停。 容器里也有一个迷你的 Linux（alpine），但只有镜像里装过的东西 —— 这就是它「轻」的原因。
- `docker exec` 进 nginx 后 `ls /usr/share/nginx/html` 有 `index.html`
- `docker logs web` 有输出

### 2.5 容器的生命周期

```bash
docker stop web    # 停止容器
docker ps          # 空 —— 默认只列运行中的
docker ps -a       # 还在！STATUS 是 Exited (0)
docker start web   # 又起来了
docker rm -f web   # 真删掉（-f = 运行中也直接删）
docker ps -a       # 现在真没了
```

- stop = 停止容器：进程停了、端口释放，但容器和可写层还在（docker ps -a 看得见）

## 三、Dockerfile：把服务打成镜像

### 3.1 Dockerfile 里五条指令各干什么

| 指令 | 意思 | 一句话 |
| --- | --- | --- |
| FROM python:3.12-slim | 基础镜像 | 地基：一个带 Python 3.12 的最小 Linux |
| WORKDIR /app | 工作目录 | 容器里默认 cd /app（没有就建） |
| COPY app.py . | 拷文件进镜像 | 把构建目录里的 app.py 拷到 /app/app.py |
| EXPOSE 8000 | 声明监听端口 | 只是说明书，不负责把端口开到宿主机 |
| CMD ["python", "app.py"] | 启动命令 | 容器起来时跑这一句 |

- COPY app.py . 里的那个点 = 上面的 WORKDIR /app。等价于 COPY app.py /app/。
- EXPOSE 和 -p 的分工：EXPOSE 是「我（镜像作者）声明我监听 8000」；-p 8081:8000 是「我（运行的人）把宿主机的 8081 接进来」。只写 EXPOSE 不写 -p，宿主机访问不到。
- 容器里的 127.0.0.1 只指容器自己，宿主机映射进来的请求到不了；要 0.0.0.0

**逐层缓存：**

① COPY . . 放前面 → 改代码后 RUN pip install 全部重跑 

② COPY requirements.txt . → RUN pip install → COPY . . → 改代码只从 COPY . . 重建（依赖层 CACHED）

### 3.2 上传到服务器

**在本地Git Bash输入：**

```bash
ssh qa "mkdir -p ~/docker/day49"
scp -r /d/work/qa-learning/week08/day49/* qa:~/docker/day49/
ssh qa "ls ~/docker/day49"
```

**输出：**

```text
01-Docker基础笔记.md
app.py
Dockerfile
```

- 为什么需要 `scp`：Docker 装在服务器上，docker build 读的是服务器上的构建目录。本地 VS Code 里改了 app.py，服务器上还是旧文件 —— 改完要重新 scp。

### 3.3 build

**在服务器上输入：**

```bash
cd ~/docker/day49
docker build -t ping-app:day49 .
```

- -t ping-app:day49 = 起名 ping-app，标签 day49(名字用项目，标签用日期或版本，这样方便辨认)
- 末尾的 . 是构建上下文：「把当前目录发给 Docker」

**输出：**

```text
[+] Building 0.7s (8/8) FINISHED                                                                                                                                                                   docker:default
 => [internal] load build definition from Dockerfile                                                                                                                                                         0.0s
 => => transferring dockerfile: 126B                                                                                                                                                                         0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                                                                                                                                          0.0s
 => [internal] load .dockerignore  
```

- 坑：Ubuntu 的 docker.io 不自带 buildx → docker build 退回 legacy builder（DEPRECATED 警告）→ apt-get install docker-buildx 后才是 [+] Building ... FINISHED

### 3.4 run 起来

**输入：**

```bash
docker run -d --name ping -p 8081:8000 ping-app:day49
```

- 结构拆解：

```text
docker run -d --name ping -p 8081:8000 ping-app:day49
            │   │              │    │    │
            │   │              │    │    └─ 镜像名:标签（最后一个位置参数，必须放最后）
            │   │              │    └─────────── 容器里进程监听的端口（app.py 的 8000）
            │   │              └─────────────── 宿主机端口（左边，外面访问的入口）
            │   └────────────────────────── 容器名字（不写就随机）
            └────────────────────────────── 后台运行（detached）
```

- 选项的顺序无所谓，镜像名必须放最后：docker run -p 8081:8000 -d --name ping ping-app:day49 也对。
- 这里容器监听端口写 8000，因为 app.py 里 HTTPServer(("0.0.0.0", 8000), ...) 监听 8000；Dockerfile 的 EXPOSE 8000 只是声明这个端口，并不负责映射。外面访问用 8081（宿主机端口）。

**检查容器是否存在：**

```bash
docker ps
```

**输出：**

```text
CONTAINER ID   IMAGE            COMMAND           CREATED         STATUS         PORTS                                         NAMES
eeb0f85e7acc   ping-app:day49   "python app.py"   9 seconds ago   Up 8 seconds   0.0.0.0:8081->8000/tcp, [::]:8081->8000/tcp   ping
```

**检查这个服务是否真的能访问：**

```bash
curl http://127.0.0.1:8081/api/ping
```

**输出：**

```text
{"ok": true, "path": "/api/ping"}
```

**列出镜像：**

```bash
docker images
```

**输出：**

```text
IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
hello-world:latest   8c1bdbe92e92       25.9kB         9.49kB    U
nginx:alpine         25a0ee122bb0        103MB         29.7MB
ping-app:day49       9ac509e51288        177MB         43.3MB    U
python:3.12-slim     5b5fe805d367        179MB         45.4MB
```

## 四、镜像 vs 容器

| - | 镜像（image） | 容器（container） |
| --- | --- | --- |
| 是什么 | 只读模板（分层叠出来的） | 镜像的一个实例（加了一层可写层） |
| 类比 | 类（class） | 实例（instance） |
| 命令 | docker images | docker ps [-a] |
| 删掉 | docker rmi | docker rm |
| 数量 | 一个镜像 | 可以起 N 个容器 |

## 五、数据卷：容器删了数据还在

### 5.1 容器可写层是临时的

**在容器里写入：**

```bash
docker exec ping sh -c "echo mark > /app/mark.txt" # 在/app下新建mark.txt，然后把 mark 写入
```

**检查是否有内容：**

```bash
docker exec ping cat /app/mark.txt
```

**输出：**

```text
mark
```

**暂停后重新运行：**

```bash
docker stop ping && docker start ping
```

**检查是否有内容的输出：**

```text
mark
```

**删除容器后重新运行镜像：**

```bash
docker rm -f ping
docker run -d --name ping2 -p 8081:8000 ping-app:day49
```

**检查是否有内容：**

```text
docker exec ping2 ls /app
```

**输出：**

```text
app.py
```

- 结论：容器里写的东西（可写层）随 docker rm 一起没了；新容器从镜像重新开始。

### 5.2 把宿主机目录挂进容器

**输入：**

```bash
mkdir -p ~/docker/site
echo '<h1>day49 v1</h1>' > ~/docker/site/index.html
docker run -d --name site -p 8082:80 -v ~/docker/site:/usr/share/nginx/html:ro nginx:alpine
curl -s http://127.0.0.1:8082
```

**输出：**

```text
<h1>day49 v1</h1>
```

**改一下文件：**

```bash
echo '<h1>day49 v2</h1>' > ~/docker/site/index.html
curl -s http://127.0.0.1:8082
```

**输出：**

```text
<h1>day49 v2</h1>
```

- -v 宿主机路径:容器路径[:ro]：ro = 只读（容器里不能改这个目录）。 左边必须是绝对路径（~/docker/site 展开后是 /root/docker/site，算绝对；直接写 docker/site 会报错）。

### 5.3 Docker 管的数据卷

**输入：**

```bash
docker volume create appdata # 创建数据卷
docker run --rm -v appdata:/data alpine:3.20 sh -c "echo hello > /data/a.txt" # 运行容器并在容器里创建a.txt，在里面写下hello，然后删除容器
docker run --rm -v appdata:/data alpine:3.20 cat /data/a.txt # 运行一个新容器，并查找a.txt里的内容
docker volume ls # 列出这台宿主机上 Docker 管理的所有命名卷
```

**`cat /data/a.txt`输出：**

```text
hello
```

**`docker volume ls`输出：**

```text
DRIVER    VOLUME NAME
local     appdata
```

- `--rm` = 容器跑完自动删，卷不删。第二个容器挂同一个卷 → 看到第一个写的文件。
- 要看用量/挂载情况用 docker system df -v
- `docker volume inspect appdata` 能看到 `Mountpoint=/var/lib/docker/volumes/appdata/_data`

### 5.4 两种挂载对比

| 方面 | bind mount（绑定挂载） | named volume（具名卷） |
| --- | --- | --- |
| 写法 | -v /root/docker/site:/usr/share/nginx/html | -v appdata:/data |
| 谁管 | 你（宿主机目录） | Docker（/var/lib/docker/volumes/） |
| 典型用途 | 静态文件、配置、代码热更新 | 数据库数据、容器间共享 |
| 换机器 | 得自己搬目录 | 用 docker volume 命令备份/迁移 |
| 删除 | 删宿主机目录 | docker volume rm（prune 默认不动卷） |

- bind mount 是你指路，Docker 去挂；named volume 是 Docker 指好路，你只报名字。底下都是宿主机磁盘上的一个目录，都在云服务器上。

### 5.5 为什么数据库必须用具名卷

1. 路径无关：代码里写 -v dbdata:/var/lib/postgresql/data，不用关心宿主机目录结构
2. 生命周期独立：docker rm 容器、重建容器、换镜像版本，卷都不受影响
3. 管理方便：docker volume ls / inspect / rm，搬运用一条命令
4. 权限/文件系统由 Docker 处理，不用自己操心目录 owner

## 六、命令速查

### 6.1 镜像 / 容器 / 卷

| 东西 | 一句话 | 类比 | 怎么查看 |
| --- | --- | --- | --- |
| 镜像 | 只读模板，分层叠起来的 | 类 | docker images |
| 容器 | 镜像的一个运行实例（+ 可写层） | 实例 / 进程 | docker ps -a |
| 数据卷 | 独立于容器生命周期的存储 | 外接硬盘 | docker volume ls |

### 6.2 常用命令速查

| 干什么 | 命令 |
| --- | --- |
| 版本 | docker --version |
| 系统信息（含镜像站） | docker info |
| 拉镜像 | docker pull nginx:alpine |
| 列镜像 | docker images |
| 列容器 | docker ps / docker ps -a |
| 跑容器 | docker run -d --name x -p 8081:80 -v 卷:路径 镜像:标签 |
| 看日志 | docker logs [-f] x |
| 进容器 | docker exec -it x sh |
| 停 / 启 | docker stop x / docker start x |
| 删容器 | docker rm [-f] x |
| 删镜像 | docker rmi 镜像:标签 |
| 建脚本镜像 | docker build -t 名字:标签 . |
| 卷 | docker volume create / ls / inspect / rm |
| 资源占用 | docker system df / docker stats --no-stream |
| 清理 | docker system prune -f |

- docker system prune 默认只清「已停容器 / 悬空镜像 / 未用网络 / 缓存」
- 带 tag 的未用镜像要 -a
- `docker system prune --volumes` 只删匿名卷；具名卷要 `docker volume rm appdata` 或 `docker volume prune -a`
- RECLAIMABLE 是「还能删多少」，不是「删了多少」

### 6.3 面试口述版

容器是共享宿主机内核的隔离进程（namespace 隔离视图、cgroups 限资源），不是虚拟机。`Dockerfile`是一份规则，Docker 按照`Dockerfile`创造镜像。镜像是一份模板，容器就是按照模板创造出来的。数据卷解决的是容器里的内容会随着容器清理被一同清理的问题。

## 七、今日 3 题

- Q107 | 镜像和容器是什么关系？docker stop 和 docker rm 差在哪？ | 镜像是模板、容器是实例；实例创建后就绑死那个镜像 ID。stop = 停止容器：进程停了、端口释放，但容器和可写层还在（docker ps -a 看得见）；rm = 连容器带可写层删掉 | 🔁 |
- Q108 | Dockerfile 的 EXPOSE 8000 和 docker run -p 8081:8000 分别做什么？少一个会怎样？ | Dockerfile 的 EXPOSE 8000 是声明我监听 8000 端口，docker run -p 8081:8000 是把宿主机的 8081 接进来。少 -p → 访问不到；少 EXPOSE → 不影响。 | 🔁 |
- Q109 | 为什么数据库数据不能直接放在容器里？数据卷怎么解决？ | 直接放在容器里会出现因为容器被删或者被重建而丢失数据。数据卷是生命周期是独立于容器的。 | 🔁 |

> 还没搞懂：

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-16（Day 49）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. 你把 `ping-app:day49` 重新 build 了（镜像 ID 变了），之前用旧镜像跑着的 `ping2` 容器会跟着变吗？为什么？要怎样才能用上新镜像？**

答：不会跟着变。因为容器是镜像的快照，创建容器时镜像是什么样容器就是什么样。用新镜像重新创造一个容器，新容器用的就是新镜像。

判：✅ **对**。容器创建时绑定的是**当时那个镜像 ID**（镜像只读层 + 可写层）；同名 tag 被重新 build 覆盖后，旧容器还是旧 ID —— 要 `docker rm` 再 `docker run` 才用上新镜像。

**Q2. 把 Dockerfile 里的 `EXPOSE 8000` 删掉，`docker run -p 8081:8000 ping-app:day49` 还能访问吗？为什么？**

答：可以访问，因为 EXPOSE 8000 只是声明在监听 8000 端口，真正负责连接的是 -p 8081:8000。

判：✅ **对**。`EXPOSE` 只是声明/文档；真正把端口映射到宿主机的是 `-p`（`EXPOSE` 只在 `docker run -P` 自动映射时用）。

**Q3. `docker stop site` 之后，云服务器上的 8082 端口还占着吗？`curl http://127.0.0.1:8082` 还能通吗？`stop` 和 `rm` 各丢什么、留什么？**

答：不占了，可以通。stop 只保留了容器名，rm 全丢了。

判：⚠️ 半对。**端口释放 —— 对**；但 **curl 不能通**（进程停了、没人监听 → Connection refused；端口空出来表示「可以给别人用」，不是「服务还在」）。
另外 **stop 保留的不是「只有名字」**：整个容器和可写层都在（`docker ps -a` 看得到 Exited (0)，`docker start` 能拉起来）；`docker rm` 才删掉容器 + 可写层。

**Q4. 两种 Dockerfile：① `COPY . .` → `RUN pip install -r requirements.txt` ② `COPY requirements.txt .` → `RUN pip install -r requirements.txt` → `COPY . .`。只改了 `app.py`（requirements.txt 没动），两种写法 build 时分别哪些层会重跑？为什么？**

答：① COPY . . 后面的层都会重跑，②只重跑 COPY . .。因为 Dockerfile 每层只在意自己和上一层有没有变化，所以变化的位置越靠上，影响的范围越大。

判：✅ **对**。缓存 key = 父层 ID + 指令 + 输入；① 里 `COPY . .` 的输入变了 → 后面的 `RUN pip install` 全失效；② 里依赖层没变 → `CACHED`，只从 `COPY . .` 开始重建（`CMD` 那步跟着重新生成）。

**Q5. 如果 `app.py` 里写成 `HTTPServer(("127.0.0.1", 8000), ...)`，`docker run -p 8081:8000` 后宿主机 `curl http://127.0.0.1:8081/api/ping` 会怎样？为什么？该怎么改？**

答：请求会进不来，因为 127.0.0.1 指的是宿主机的地址，只有宿主机可以连接，外网连接不到。把 HTTPServer(("127.0.0.1", 8000), ...) 改成 HTTPServer(("0.0.0.0", 8000), ...)。

判：⚠️ 半对。结论和改法对；**但原因说反了**：容器里的 `127.0.0.1` 指的是**容器自己**的 loopback（容器里的「本机」），不是宿主机。`-p` 把流量转到容器网卡 IP:8000，进程只听容器 loopback 收不到 —— 所以是连宿主机 `curl 127.0.0.1:8081` 也不通，不是「外网连接不到」。