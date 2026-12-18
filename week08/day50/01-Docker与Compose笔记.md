# Day 50 ｜ Docker 续 + compose：一条命令起两个服务

> 日期：2026-12-17（周四）｜ 任务 #27 第 2/2 天 + #28
> 产出：`week06/project1/Dockerfile` + `week08/day49/docker-compose.yml` + `nginx.conf`

## 一、今天做成了什么

- 把`week06/project1`打包成镜像，并且学会使用`compose`构建镜像和运行容器

## 二、项目 1 打成镜像（逐层缓存）

### 2.1 第一步：新建 week06/project1/Dockerfile

| 指令 | 作用 | 为什么这样写 |
| --- | --- | --- |
| FROM python:3.12-slim | 基础镜像（带 Python 3.12 的最小 Linux） | 够小，不带多余东西 |
| WORKDIR /app | 容器里的工作目录 | 后面 COPY 的相对路径都在这 |
| COPY requirements.txt . | 只拷依赖清单 | 这一层的哈希只由 requirements.txt 决定 |
| RUN pip install ... | 装依赖 | `-i https://mirrors.aliyun.com/pypi/simple` 走国内源；--no-cache-dir 不把 pip 缓存打进镜像 |
| COPY . . | 拷全部代码（testcases / data / conftest …） | 放在依赖后面 → 改代码不重装依赖 |
| CMD ["python", "-m", "pytest"] | 容器起来就跑测试 | 用 python -m pytest，保证用这个 Python 环境里的 pytest |

### 2.2 第二步：新建 week06/project1/.dockerignore

- 用来剔除一些不该进镜像（缓存 / 产物）文件；而且不在构建上下文里 → 它们变了也不会让 COPY . . 的缓存失效。

### 2.3 第三步：上传 + build + run

**上传：**

```bash
ssh qa "rm -rf ~/docker/day50/project1 && mkdir -p ~/docker/day50"
scp -r /d/work/qa-learning/week06/project1 qa:~/docker/day50/
```

- 因为 `.dockerignore` 是隐藏文件，所以 `scp .../*` 传不上它，要用 scp -r 整个目录

**构建镜像：**

```bash
cd ~/docker/day50/project1
docker build -t project1-tests:day50 .
```

**输出：**

```text
[+] Building 18.2s (10/10) FINISHED                                                  docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 336B                                                           0.0s
···
```

**运行容器后删除：**

```bash
docker run --rm project1-tests:day50
```

**输出：**

```text
...................                                                      [100%]
19 passed in 19.10s
```

### 2.4 验证逐层缓存

**在服务器上给一个测试文件加一行注释：**

```bash
echo "# day50 cache test" >> testcases/test_smoke.py
docker build -t project1-tests:day50 .
```

**输出：**

```text
···
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simpl  0.0s
 => [5/5] COPY . .                                                                             0.0s
···
```

| 看到 | 说明 |
| --- | --- |
| COPY requirements.txt . CACHED | 依赖清单没变 |
| RUN pip install CACHED | 依赖层没重跑 ✅（这就是昨天说的「改代码不重装依赖」） |
| COPY . . 重新执行 | 测试文件变了 → 从这层开始重建 |

## 三、compose 是什么

### 3.1 手工敲和 compose 的对应

| 昨天手工敲的 | compose 里对应的 |
| --- | --- |
| docker build -t ping-app:day49 . | services.app.build: . |
| -p 8081:8000 | ports: ["8081:8000"] |
| --name ping | 服务名 + 自动命名（<目录>-app-1） |
| docker run -d | docker compose up -d |
| docker ps | docker compose ps |
| docker logs ping | docker compose logs app |
| docker exec -it ping sh | docker compose exec app sh |
| docker rm -f ping | docker compose down |

- compose 是一份「想要的最终状态」的说明书（声明式），docker compose 负责把当前状态调整到说明书所描述的状态
- Dockerfile 把「一个服务怎么装」写死，compose 把「一组服务怎么一起跑」写死 —— 一条 up 起来，一条 down 拆掉。

### 3.2 如何读 compose

**最小的compose：**

```yaml
services:
  app:
    build: .
    ports:
      - "8081:8000"
```

| 字段 | 意思 |
| --- | --- |
| services: | 必填，下面每个 key = 一个服务 |
| app: | 服务名（同一 compose 网络里的 DNS 名） |
| build: . | 用当前目录的 Dockerfile 构建（. 是 compose 文件所在目录） |
| ports: | 端口映射，「宿主机:容器」 |
| 注意 | version: 不用写 —— compose v2 已废弃，写了只有 warning |

- 缩进=层级、-=列表、冒号后要空格、"8084:80" 要加引号（完整版在 `方法论/Docker-compose-怎么记字段.md`）

### 3.3 compose 自动建了什么

| 自动创建 | 默认名字（目录名 = day49） | 有什么用 |
| --- | --- | --- |
| 网络 | day49_default | 所有服务接入 → 同网内用服务名互访（DNS） |
| 容器 | day49-app-1 / day49-web-1 | docker compose ps 看得到 |
| 项目名 | 目录名（day49） | 换目录 = 换项目名；-p xxx 可以改 |

## 四、compose 两个服务：nginx 反代 app

### 4.1 第一步：新建 week08/day49/docker-compose.yml

```yaml
services:
  app:
    build: .
    expose:
      - "8000"
  web:
    image: nginx:alpine                                  # ① 用现成镜像，不自己 build
    ports:
      - "8084:80"                                        # ② 宿主机 8084 → web 的 80
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro   # ③ 把我们的配置挂进去
    depends_on:
      - app                                              # ④ 先起 app，再起 web
```

- app 的 8000 没写 ports: → 宿主机 curl 127.0.0.1:8000 不通；expose: ["8000"] 只是声明（同网络内不写 expose 也能通）

### 4.2 第二步：新建 week08/day49/nginx.conf

```conf
server {
    listen 80;

    location / {
        proxy_pass http://app:8000;
    }
}
```

- app 不是 IP、也不是容器名 —— 是 compose 里的服务名（在同一 compose 网络里 = DNS 名）。
- `proxy_pass http://app:8000`; 末尾没有 / → 原样把 /api/ping 转过去。 :ro = nginx 只读这个配置文件。

### 4.3 第三步：上传 + 启动

**本地进行上传：**

```bash
ssh qa "mkdir -p ~/docker/day49"
scp -r /d/work/qa-learning/week08/day49/* qa:~/docker/day49/
```

**服务器上构建镜像：**

```bash
cd ~/docker/day49
docker compose up -d --build
```

**输出：**

```text
[+] Building 0.6s (10/10) FINISHED
 => [internal] load local bake definitions                                                     0.0s
 => => reading from stdin 473B                                                                 0.0s
···
[+] Running 4/4
 ✔ day49-app              Built                                                                0.0s
 ✔ Network day49_default  Created                                                              0.1s
 ✔ Container day49-app-1  Started                                                              0.4s
 ✔ Container day49-web-1  Started                                                              0.8s
```

### 4.4 验证

**检查容器是否存在：**

```bash
docker compose ps
```

**输出：**

```text
NAME          IMAGE          COMMAND                  SERVICE   CREATED       STATUS       PORTS
day49-app-1   day49-app      "python app.py"          app       2 hours ago   Up 2 hours   8000/tcp
day49-web-1   nginx:alpine   "/docker-entrypoint.…"   web       2 hours ago   Up 2 hours   0.0.0.0:8084->80/tcp, [::]:8084->80/tcp
```

**检查这个服务是否真的能访问：**

```bash
curl -s http://127.0.0.1:8084/api/ping
```

**输出：**

```text
{"ok": true, "path": "/api/ping"}
```

**检查GET /api/ping 的访问记录：**

```bash
docker compose logs web
```

**输出：**

```text
web-1  | 172.18.0.1 - - [17/Dec/2026:10:31:03 +0000] "GET /api/ping HTTP/1.1" 200 33 "-" "curl/7.81.0" "-"
```

**输入：**

```bash
docker compose exec web wget -qO- http://app:8000/api/ping
```

**输出：**

```text
{"ok": true, "path": "/api/ping"}
```

- 证明：服务名 app 在 web 容器里能解析
- 如果 curl 8084 返回 502 Bad Gateway：app 还没起来 —— depends_on 只管「先起」，不管「ready」；等一下再 curl，或看 docker compose logs app。

### 4.5 加练（12/18 早上）：healthcheck + service_healthy

- 给 app 加 healthcheck:（4 个字段），给 web 的 depends_on 换成 app: condition: service_healthy

**四个字段表：**

| 字段 | 意思 |
| --- | --- |
| test | 在容器里执行的命令：退出码 0 = 健康，非 0 = 不健康。 ["CMD", ...] 是 exec 形式（不经过 shell）；["CMD-SHELL", ...] 才经过 shell |
| interval | 每隔多久探测一次 |
| timeout | 单次探测超时 |
| retries | 连续失败几次判定 unhealthy |

**退出码怎么来的：**

- urlopen(...) 成功（2xx）→ 不抛异常 → Python 正常结束 → 退出码 0 → healthy；连不上或返回 4xx/5xx → 抛异常 → 退出码 1 → 不健康。127.0.0.1 指的是 app 容器自己（所以是 app 容器内自己能访问）

**depends_on 两种写法对比：**

- `- app`：先启动 `app` 然后立刻运行容器
- `app: condition: service_healthy`：先启动 `app`，健康检查通过后运行容器

**实测输出：**

- Container day49-app-1 Healthy 5.9s → Container day49-web-1 Started 6.0s；ps 里 app 状态显示 (healthy)，web 比 app 晚约 6 秒启动

## 五、compose 命令 + 生命周期 + 坑

### 5.1 命令速查

| 命令 | 干什么 |
| --- | --- |
| docker compose up -d | 起（后台） |
| docker compose up -d --build | 先 build 再起 |
| docker compose ps | 列出 compose 的容器(默认只列运行中的) |
| docker compose ps -a | 列出 compose 的容器(包含已停的) |
| docker compose logs [-f] web | 看某个服务的日志 |
| docker compose exec web sh | 进容器 |
| docker compose restart web | 重启某个服务 |
| docker compose stop / start | 停 / 起（不删） |
| docker compose down | 停 + 删容器 + 删网络（不删镜像 / 卷） |
| docker compose down -v | 连命名卷一起删（慎用） |
| docker compose build | 只 build 不起 |
| docker compose ls | 本机有哪些 compose 项目 |
| docker compose config | 校验 / 展开 yaml（含变量替换） |

**`docker compose config`的输出：**

```text
name: day49
services:
  app:
    build:
      context: /root/docker/day49
      dockerfile: Dockerfile
    expose:
      - "8000"
    networks:
      default: null
  web:
    depends_on:
      app:
        condition: service_started
        required: true
    image: nginx:alpine
    networks:
      default: null
    ports:
      - mode: ingress
        target: 80
        published: "8084"
        protocol: tcp
    volumes:
      - type: bind
        source: /root/docker/day49/nginx.conf
        target: /etc/nginx/conf.d/default.conf
        read_only: true
        bind:
          create_host_path: true
networks:
  default:
    name: day49_default
```

- yaml 的“语法检查器”，比肉眼可靠

### 5.2 三个易混点

| 问题 | 答案 |
| --- | --- |
| docker ps 和 docker compose ps 区别？ | docker ps 看所有容器；compose ps 只看当前项目（目录）的 |
| depends_on 保证什么？ | 只保证启动顺序（先起 app 再起 web），不保证 app ready → 第一次可能 502 |
| 改了代码/nginx.conf 怎么办？ | 改代码或 Dockerfile → up -d --build；只改挂载的 nginx.conf → exec web nginx -s reload 或 restart web |

## 六、今日 3 题

- Q110 | Dockerfile 里为什么 COPY requirements.txt . 要放在 RUN pip install 前面？COPY . . 放前面会怎样？ | 把依赖和项目分开，进行逐层缓存。放在前面会导致代码变化，COPY . . 之后的层都会重跑（RUN pip install 也重跑）；前面的 FROM、WORKDIR 还是 CACHED | 🔁 |
- Q111 | compose 文件里 `proxy_pass http://app:8000` 的 app 是什么？depends_on 能保证 nginx 一定拿到 200 吗？ | app 指的是compose 里的服务名，服务名 = 同一网络里的 DNS 名。不能保证，depends_on 只负责先开，如果开完之后有延迟 depends_on 保证不了能返回 200 | 🔁 |
- Q112 | docker compose up -d --build 和 docker compose down 分别做了什么？down 不删什么？ | `docker compose up -d --build` 先 build 再起，`docker compose down` 先停再删容器最后删网络。不删镜像和数据卷。 | ✅ |

> 还没搞懂：

> **写完后跑** `python tools/sync_qa.py`
> **体检**：VS Code `Ctrl+Shift+B` → 「体检笔记：当前文件（自动找手册）」，红项改完再提交

## 今日问答（AI 提问）

> 2026-12-17（Day 50）｜ 判定：✅ 答对 / ⚠️ 半对（附正确说法）/ ❌ 错（附纠正）

**Q1. 如果 Dockerfile 写成 `COPY . .` → `RUN pip install -r requirements.txt`（`COPY` 在前），只改一个测试文件重新 build：哪些层会重跑？是「整个镜像都重建」吗？为什么？**

答：COPY . .后面的会重跑，不是，因为 Dockerfile在意的只有前一层和自身是否有变化，所以需要重跑的层是出现变化的层及以后

判：✅ **对**。缓存失效 = 「变化的那一层 + 它后面的所有层」；`FROM` / `WORKDIR` 那两层还是 CACHED。

**Q2. compose 里 app 只写了 `expose: ["8000"]`、没写 `ports:` —— 宿主机 `curl 127.0.0.1:8000` 能通吗？为什么？`expose` 到底是给谁看的？**

答：不能通，因为expose只是声明，真正连接的是ports。不知道是给谁看的

判：⚠️ 半对。结论对（`expose` 不是发布端口 → 宿主机不通）；但「给谁看」没答出来：`expose` 是**声明 / 文档** —— `docker image inspect`（EXPOSE）/ `docker compose ps`（`8000/tcp`）能看到它；`docker run -P` 会按它自动映射随机宿主端口。它不让外部访问。

**Q3. `docker compose up -d` 连跑两次会发生什么？为什么这和把 `docker run --name x ...` 写进 shell 脚本跑两次不一样？**

答：docker compose up -d 连跑两次不会发生什么，因为compose是声明式，只要没有变化运行几次都是一样的。shell脚本跑2次，会运行2次容器，因为shell脚本是命令式，就算最后结果一样，也按照次数运行

判：✅ **对**。补一个细节：shell 脚本里如果带 `--name x`，第二次其实是**报 name 冲突**；不带 name 才会起第二个容器 —— 但「命令式重复执行 vs 声明式只对齐状态」这个本质说对了。

**Q4. `.dockerignore` 里排除 `__pycache__/`：除了「不进镜像」，它还帮了什么？如果没有它，改了 `__pycache__` 里的文件会怎样？**

答：还帮了镜像的逐层缓存。如果没有它，改了 __pycache__ 里的文件会导致COPY . .缓存失效。

判：✅ **对**。上下文里的文件变了 → `COPY . .` 的输入哈希变 → 它和后面的层重跑；`.dockerignore` 把文件移出上下文，既不进镜像也不误伤缓存。

**Q5. Dockerfile 里 `RUN pip install ...` 和 `CMD ["python", "-m", "pytest"]` 有什么区别？（什么时候执行？为什么测试不在 build 时用 `RUN` 跑？为什么用 `python -m pytest` 而不是 `pytest`？）**

答：RUN pip install是在装依赖的时候运行，CMD 是在运行容器的时候运行。为什么不用RUN跑不知道。python -m pytest可以指定使用该环境下的pytest，在有多python环境下尤其重要

判：⚠️ 半对。`RUN` 是**构建时**执行（结果固化成一层），`CMD` 是**容器启动时**执行 ✓；`python -m pytest` 也说对了。**为什么不用 `RUN` 跑测试**：`RUN pytest` 只在 build 时跑一次、结果被缓存（第二次 build `CACHED`，根本不再跑）→ 每次 `docker run` 要真跑测试，就得放 `CMD`。
