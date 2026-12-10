---
title: 本地 Compose
description: 使用命名卷的自包含环境，不进行主机绑定挂载。
---

`compose.local.yml` 运行完整的 OpenOju，不挂载主机目录。Postgres、MinIO、
数据和媒体都存放在命名的 Docker 卷中。

## 启动

```bash
make local-up
```

`scripts/local-env.sh` 创建权限为 `600` 的 `.env.local`、生成密钥，并使用
`http://localhost:8000` 上的 API。

如果端口已被占用：

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## 组件

| 组件 | 持久化 |
|---|---|
| Postgres | 卷 `openoju-local_postgres` |
| MinIO | 卷 `openoju-local_minio` |
| 任务数据/日志 | 卷 `openoju-local_data` |
| 媒体/临时文件 | 卷 `openoju-local_media` |

不会创建 `/srv`、`/mnt`、home 或 `./data` 的绑定挂载。按路径导入和文件夹
监视器被禁用；上传通过 UI/API 进入 MinIO。

## 运维

```bash
make local-logs
make local-down      # preserva volumes
make local-reset     # remove volumes e todos os dados
```

## 使用场景

| 场景 | Compose |
|---|---|
| 在不改动主机的情况下评估 | `compose.local.yml` / `make local-up` |
| 使用绑定挂载的开发 | 根目录的 `docker-compose.yml` |
| 生产 | Kubernetes |

## 文档截图

截图演示使用同一 Compose，但采用隔离项目：

```bash
./scripts/screenshots/demo_up.sh
./scripts/screenshots/demo_down.sh
```

它使用独立端口（8099/9099）、`openoju:demo` 镜像和 `openoju-demo_*` 卷，
不会影响你的本地或生产环境。媒体始终为合成内容。

## 下一步

- [快速入门](/getting-started/quickstart/)
- [生产部署](/operations/deployment/)
