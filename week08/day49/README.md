# Day 49 ｜ Docker 基础：镜像 / 容器 / 数据卷

**今天只回答一个问题：为什么「在我电脑上能跑」的代码，换台机器就不行？**
→ 把「运行环境 + 依赖 + 代码」打成**镜像**，任何装了 Docker 的机器 `docker run` 出**容器** —— 环境跟着代码走。

## 产物

| 文件 | 作用 |
|---|---|
| `app.py` | 12 行 Python HTTP 服务：`/api/ping` → `{"ok": true, "path": "..."}`，绑 `0.0.0.0:8000` |
| `Dockerfile` | 5 条指令：`FROM python:3.12-slim` / `WORKDIR /app` / `COPY app.py .` / `EXPOSE 8000` / `CMD ["python", "app.py"]` |
| `01-Docker基础笔记.md` | 512 行：容器 / Dockerfile / 镜像 vs 容器 / 数据卷 / 命令速查 + 口述版 / 今日 3 题 / 今日问答 5 题 |

> Docker 装在**云服务器**（`ssh qa`），本机没装（没有 docker / WSL）——
> 构建目录在服务器 `~/docker/day49/`，不在仓库里。

## 实测结果

| 动作 | 结果 |
|---|---|
| `docker run hello-world` | `Hello from Docker!` |
| `docker run -d --name web -p 8081:80 nginx:alpine` | `curl 127.0.0.1:8081` → `Welcome to nginx!` |
| `docker build -t ping-app:day49 .` | buildx：`[+] Building ... FINISHED`（legacy 下是 `Successfully built`） |
| `docker run -d --name ping -p 8081:8000 ping-app:day49` | `curl 127.0.0.1:8081/api/ping` → `{"ok": true, "path": "/api/ping"}` |
| `-v ~/docker/site:/usr/share/nginx/html:ro` 改 index.html | curl **立刻**从 v1 变 v2（不用重启容器） |
| `-v appdata:/data` + `--rm` | 容器删了，`cat /data/a.txt` 还是 `hello` |
| 容器里写 `mark.txt` → stop/start → `rm -f` 后重跑 | stop/start 还在；rm 后新容器没有（可写层没了） |

## 怎么跑

```bash
# 本地：写 app.py / Dockerfile 后上传
ssh qa "mkdir -p ~/docker/day49"
scp -r /d/work/qa-learning/week08/day49/* qa:~/docker/day49/

# 服务器：build + run + 验
cd ~/docker/day49
docker build -t ping-app:day49 .
docker run -d --name ping -p 8081:8000 ping-app:day49
curl http://127.0.0.1:8081/api/ping
```

> 一次性环境（12/16 已做）：`apt-get install -y docker.io docker-compose-v2 docker-buildx`；
> `/etc/docker/daemon.json` 配 `registry-mirrors: ["https://docker.m.daocloud.io"]`（Docker Hub 直连无响应）。

## 今天踩的坑

- **本机没 Docker、Docker Hub 直连不通** → Docker 装服务器 + 配 `docker.m.daocloud.io` 镜像（`docker.1ms.run` 429）
- **Ubuntu `docker.io` 不自带 buildx** → `docker build` 退回 legacy builder（`DEPRECATED` / `Step 1/5`）→ `apt-get install docker-buildx`
- **`docker stop` 后端口立刻释放**（不是「暂停」）；容器和可写层还在（`docker ps -a` 看得见）
- **`EXPOSE` 只是声明**，不负责映射 —— 少 `-p` 才访问不到，少 `EXPOSE` 不影响
- **容器里绑 `127.0.0.1`** 只指容器自己 → 宿主机 curl 不通，要 `0.0.0.0`
- **改本地文件要重新 scp + build** —— 镜像里是快照（改代码不会自动进容器）
- **`docker system prune -f`** 不清带 tag 的未用镜像（要 `-a`）、**不动具名卷**（`--volumes` 只删匿名卷 → `docker volume rm appdata` / `docker volume prune -a`）
- **`docker system df` 的 RECLAIMABLE 是「还能删多少」**，不是「删了多少」

## 判据验收（重排表 #27 第 1/2 天）

| 判据 | 结果 |
|---|---|
| **能跑容器**（#27 硬判据） | ✅ hello-world / nginx / 自建 ping-app |
| 镜像 / 容器 / 数据卷 三个概念 | ✅ 笔记 §四 / §五 |
| Dockerfile 五条指令 + `EXPOSE` vs `-p` | ✅ |
| 两种挂载（bind / named volume） | ✅ 都实测 |
| 逐层缓存（requirements.txt 单独 COPY） | ✅ 笔记 §3.1 |
| 笔记 + 今日 3 题（Q107–Q109） | ✅ 512 行 |
| 今日问答 5 题 | ✅ **3 对 2 半对**（Q3 / Q5 半对） |

## 加练（12/17 早上做）

**验证「镜像不可变」**——容器里写个文件，看 stop/start 和 rm 重跑有什么不同（见 Day49 手册 §12）。

- [x] `docker run -d --name immut -p 8083:8000 ping-app:day49`
- [x] `docker exec immut sh -c "echo hi > /app/mark.txt"`
- [x] ① `docker stop immut && docker start immut` → 文件**还在**（同一个容器，可写层还在）
- [x] ② `docker rm -f immut` + 用同一镜像新起容器 → 文件**没了**（新容器从镜像重新来）
- [x] 能说出「为什么数据库必须挂卷」

> **实测（12/17 早上）**：`hi,12.17` 在 stop/start 后还在；`rm -f` 后新容器 `immut2` 的 `/app` 只剩 `app.py`。可写层和容器同生共死 —— 数据要活得比容器久，就得挂卷。
>
> 今天笔记 §5.1 已用 `ping` / `ping2` 做过同一组实验。

## 明天（12/17 周四，Day 50）

**Docker 续 + compose（#27 第 2 天 + #28）** —— 一条 `docker compose up` 起多个服务；把项目 1 塞进镜像（requirements.txt 分层缓存）。
