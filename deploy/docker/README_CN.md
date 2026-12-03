# iBreed v0.1 · Linux 容器部署

这套镜像只有一条验收标准：**本机构建出来的镜像，搬到 Linux 服务器上跑起来，功能与 Windows 工作机一致**。
所以科学计算环境（R 4.6.2、5 套 R 库、5 套 Python 环境、bcftools 1.25）是**打进镜像**的，不从宿主机挂载、不在服务器上编译。

## 一、镜像构成

| 镜像 | 内容 | Dockerfile |
| --- | --- | --- |
| `igs-platform-runtime:4.6.2` | R 4.6.2、5 套 R 库、5 套 Python 环境、bcftools 1.25 | `Dockerfile.runtime` |
| `igs-platform-api:0.1.0` | 运行时 + 后端 / worker | `Dockerfile.backend` |
| `igs-platform-web:0.1.0` | 前端静态资源 + nginx 反代 | `Dockerfile.frontend` |

运行时镜像内部布局与 Windows 的 `PLATFORM_RUNTIME` 一一对应：

```
/opt/igs/runtime/r/libraries/{general,g4,igs,bglr,phenotyping}
/opt/igs/runtime/python/{scientific,igs-model,scikit-allel,bioframe,gffutils}
/opt/igs/runtime/tools/bcftools
/usr/local/bin/Rscript
```

R 包清单见 `runtime/r-libs/*.txt`，Python 包清单见 `runtime/requirements/*.txt`。

## 二、文件说明

| 文件 | 用途 |
| --- | --- |
| `docker-compose.yml` | **源码构建**：本机/CI 用，含 `build:` |
| `docker-compose.images.yml` | **镜像运行**：服务器用，无 `build:` |
| `runtime.linux.env` | 33 个 `IGS_*` 变量，由脚本生成，不手改 |
| `runtime/gen-linux-env.py` | 从 Windows 的 `RUNTIME/environment.json` 生成上一行 |
| `runtime/verify-runtime.sh` | 构建期校验，任何一个工具缺失就让构建失败 |
| `.env.example` | 部署事实：公网域名、端口、模型计费模式 |

## 三、本机构建

在源码根目录（含 `backend/` 的目录）执行：

```powershell
docker compose -f deploy/docker/docker-compose.yml build
```

构建期会跑 `verify-runtime.sh`，逐个检查环境契约里点名的可执行文件与库目录。

## 四、导出与搬运

```powershell
docker save -o ibreed-v0.1-images.tar igs-platform-runtime:4.6.2 igs-platform-api:0.1.0 igs-platform-web:0.1.0
```

把 `ibreed-v0.1-images.tar` 和 `deploy/docker/` 整个目录传到服务器。

## 五、服务器上线

```bash
docker load -i ibreed-v0.1-images.tar
```

```bash
cd docker && cp .env.example .env
```

编辑 `.env`——`IGS_PUBLIC_HOSTS` 和 `IGS_PUBLIC_ORIGINS` 必须填真实域名，否则 API 会拒绝请求：

```bash
docker compose -f docker-compose.images.yml up -d
```

浏览器打开 `http://服务器:8080`。

## 六、环境变量

平台通过 `IGS_*` 变量按绝对路径寻址科学计算工具。容器里的一份由脚本生成，不手写：

```powershell
python deploy/docker/runtime/gen-linux-env.py --source <发布包>/RUNTIME/environment.json --out deploy/docker/runtime.linux.env
```

生成规则：反斜杠转正斜杠、`;` 转 `:`、`Scripts\python.exe` 转 `bin/python`、
`R-4.6.2\bin\Rscript.exe` 转 `/usr/local/bin/Rscript`。
新增变量时重新生成即可，Windows 与容器两侧不会漂移。

## 六之一、账号与工作区

容器模式下 `IGS_AUTH_REQUIRED` 默认为开。未登录的访客可以浏览全部界面，
但任何写入、分析、下载都返回 401 `AUTH_REQUIRED`；拦在网关层，不依赖前端藏按钮。

**每个账号一个独立数据库和存储目录**，不是靠每张表加 namespace 列过滤：

```
/data/storage/state.sqlite3          ← 操作员 iBreed 的库（老数据在这里）
/data/storage/users/u_alice/         ← alice 的库、任务目录、产物
/data/storage/users/u_bob/
/data/storage/users/guest/           ← 未登录访客，空的
```

隔离是文件布局的属性，所以不存在「某个查询忘了加过滤条件」导致串号。配额、任务队列、
产物也因此天然按账号分开。worker 会为每个工作区各起一个线程来领取任务。

首次启动时如果账号表为空，会创建一个操作员账号（默认 `iBreed` / `070809`，角色 owner）。
密码以 scrypt 哈希存储，不落明文；会话是随机 token，库里只存 SHA-256，
HttpOnly cookie，默认 7 天。

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `IGS_AUTH_REQUIRED` | 容器模式 `1`，本地 `0` | 关掉就等于回到无登录的单用户模式 |
| `IGS_SEED_USER` / `IGS_SEED_PASSWORD` | `iBreed` / `070809` | 只在账号表为空时生效，已改过的密码不会被覆盖 |
| `IGS_REGISTRATION_OPEN` | `0` | 注册页一直存在，打开这个才允许自助注册 |
| `IGS_COOKIE_SECURE` | 有 HTTPS origin 时自动 `1` | 走明文 HTTP 时必须为 `0`，否则浏览器不回传 cookie |
| `IGS_SESSION_DAYS` | `7` | 会话有效期 |

> 默认密码写在镜像里。正式对外开放前，登录后在设置里改掉，或部署时用
> `IGS_SEED_PASSWORD` 覆盖。上线后头像菜单里有「退出登录」。

## 七、上线检查清单

- `.env` 里 `IGS_PUBLIC_HOSTS` / `IGS_PUBLIC_ORIGINS` 填真实域名。
- 确认登录闸门生效：未登录状态下上传应返回 401（`smoke-test.sh` 会检查）。
- `IGS_MODEL_ACCESS=byok`：访客自带 API Key，平台不承担模型费用；密钥只存在于请求头，不落盘、不进日志。
- 前置反向代理需透传 `Host`，并配置 HTTPS（BYOK 模式下建议强制 HTTPS）。
- 数据卷 `igs-data` 挂在 `/data`，备份它即可。

## 八、常见故障

| 现象 | 原因 |
| --- | --- |
| `HOST_FORBIDDEN` | `.env` 的 `IGS_PUBLIC_HOSTS` 没包含浏览器地址栏里的域名:端口 |
| api 容器 unhealthy | 看 `docker compose logs api`，多半是存储目录权限或迁移失败 |
| 科学工具报「不可用」 | 容器内运行 `docker exec <api> /opt/igs/runtime/verify-runtime.sh` |
