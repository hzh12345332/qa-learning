# Day 50 ｜ Docker 续 + compose：一条命令起两个服务

**Dockerfile 把「一个服务怎么装」写死，compose 把「一组服务怎么一起跑」写死 —— 一条 `up` 起来，一条 `down` 拆掉。**

> 完整记录在 `01-Docker与Compose笔记.md`；今天改的文件分散在 3 个目录（AGENTS §一：compose 跟项目走）。

## 产物

| 文件 | 作用 |
|---|---|
| `week06/project1/Dockerfile` | 项目 1 镜像：依赖层（`COPY requirements.txt` → `RUN pip install` 阿里源）在前、代码层（`COPY . .`）在后，`CMD ["python", "-m", "pytest"]` |
| `week06/project1/.dockerignore` | 排除 `__pycache__/` `*.pyc` `.pytest_cache/` `reports/` `.venv*` |
| `week08/day49/docker-compose.yml` | 两个服务：`app`（`build: .`，`expose 8000`）+ `web`（`nginx:alpine`，`8084:80`，挂 `nginx.conf`，`depends_on: app`） |
| `week08/day49/nginx.conf` | 反代：`proxy_pass http://app:8000` |
| `week08/day50/01-Docker与Compose笔记.md` | 374 行：项目 1 镜像 + compose 是什么 + 两服务 + 命令/坑 + 今日 3 题 + 今日问答 5 题 |

## 实测结果

| 动作 | 结果 |
|---|---|
| `docker run --rm project1-tests:day50` | **`19 passed in 19.10s`** |
| 改测试文件后重新 build | `COPY requirements.txt` / `RUN pip install` **CACHED**，只从 `COPY . .` 重建 |
| `docker compose up -d --build` | 1 网络 `day49_default` + 2 容器 `day49-app-1` / `day49-web-1` |
| `curl -s http://127.0.0.1:8084/api/ping` | `{"ok": true, "path": "/api/ping"}` |
| `docker compose exec web wget -qO- http://app:8000/api/ping` | 同样 JSON —— **服务名 = DNS 名** |
| `docker compose logs web` | `GET /api/ping HTTP/1.1" 200` |
| `docker compose down` | 容器 / 网络没了，**镜像 / 卷还在** |

## 怎么跑

```bash
# 一、项目 1 镜像
ssh qa "rm -rf ~/docker/day50/project1 && mkdir -p ~/docker/day50"
scp -r /d/work/qa-learning/week06/project1 qa:~/docker/day50/
ssh qa "cd ~/docker/day50/project1 && docker build -t project1-tests:day50 . && docker run --rm project1-tests:day50"

# 二、compose（app + nginx）
scp -r /d/work/qa-learning/week08/day49/* qa:~/docker/day49/
ssh qa "cd ~/docker/day49 && docker compose up -d --build"
curl -s http://127.0.0.1:8084/api/ping
ssh qa "cd ~/docker/day49 && docker compose down"
```

## 今天踩的坑 / 结论

- **`COPY . .` 放前面** → 改一行测试 `RUN pip install` 就重跑；依赖层必须在代码层前（改代码才只重建 `COPY . .` 之后）
- **compose 是声明式**：`up -d` 连跑两次不重复建；shell 脚本是命令式（带 `--name` 第二次直接报 name 冲突）
- **`expose` 只是声明**，不发布端口 → 宿主机访问要 `ports:`
- **`proxy_pass http://app:8000` 的 `app` 是服务名**（同一 compose 网络里 DNS 名），不是容器名
- **`depends_on` 只保证启动顺序**，不保证 ready
- **`docker compose down` 不删镜像 / 卷**（`-v` 才删卷）
- **`RUN` 在构建时执行（结果被缓存）** → 测试要放 `CMD` 才能在每次 `docker run` 时真跑
- `.dockerignore` 是隐藏文件 → `scp ... *` 传不上去，用 `scp -r 整个目录`

## 判据验收（重排表 #27 第 2/2 天 + #28）

| 判据 | 结果 |
|---|---|
| #27 收尾：项目 1 打成镜像 | ✅ 19 passed |
| 逐层缓存（改测试 → `RUN pip install` CACHED） | ✅ |
| **#28 判据：compose 文件** | ✅ `week08/day49/docker-compose.yml` |
| 多服务起通（app + nginx） | ✅ `curl :8084/api/ping` 200 |
| 服务名 DNS | ✅ `exec web wget http://app:8000/api/ping` 通 |
| 今日 3 题（Q110–Q112） | ✅ |
| 今日问答 5 题 | ✅ **3 对 2 半对**（Q2 / Q5 ⚠️） |

## 加练（12/18 早上做）

**给 `app` 加 healthcheck，让 `web` 等 app「健康」了再起** —— 知道 `depends_on` 不够用（见 Day50 手册 §12）。

- [x] `week08/day49/docker-compose.yml` 给 app 加 `healthcheck:`、web 的 `depends_on` 改成 `app: condition: service_healthy`
- [x] `docker compose up -d --build` 后 `docker compose ps` 里 app 的 STATUS 看到 `(healthy)`
- [x] 能说出 `depends_on: - app` 和 `condition: service_healthy` 的区别

> **实测（12/18 早上）**：`up -d --build` 输出 `Container day49-app-1 Healthy 5.9s` → `Container day49-web-1 Started 6.0s`；`ps` 里 app `Up 20 seconds (healthy)`，web 比 app 晚约 6 秒起 —— `condition: service_healthy` 生效。

## 明天（12/18 周五，Day 51）

**Jenkins 安装 + pipeline 基础（#29）** —— 重排表写「预计会卡」；⚠️ 内存 available 约 1 GB，装之前先加 swap。
