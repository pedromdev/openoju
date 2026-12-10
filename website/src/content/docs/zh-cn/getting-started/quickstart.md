---
title: Docker 快速入门
description: 使用隔离卷在本地启动 OpenOju 并上传第一个视频。
---

本指南在单台主机上启动完整的 OpenOju，无需挂载主机上的敏感目录。Postgres、
MinIO、数据和媒体都存放在命名的 Docker 卷中。

## 要求

- Docker 24+，带 Compose v2
- Python 3.12（用于生成 `.env.local` 的脚本）
- 4 GB 可用内存（分析使用 OpenCV）

## 启动

```bash
make local-up
```

`local-up` 目标会运行 `scripts/local-env.sh` 并启动 `compose.local.yml`。
首次执行时它会：

1. 生成权限为 `600` 的 `.env.local` 和随机密钥；
2. 构建 API/Worker 镜像；
3. 应用数据库迁移；
4. 启动 Postgres、MinIO、API、Worker、Dispatcher 和维护任务。

服务：

| 服务 | URL |
|---|---|
| 应用 | `http://localhost:8000` |
| MinIO (S3) | `http://localhost:9000` |

如果 8000 端口已被占用：

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## 初始设置

获取设置令牌：

```bash
grep OJU_SETUP_TOKEN .env.local
```

打开 `http://localhost:8000`。在安装尚未创建组织时，应用会重定向到 `/setup`。

:::note
OpenOju 界面目前仅提供葡萄牙语版本。本页截图显示的是葡萄牙语界面。
:::

![本地登录页面](/screens/login.png)

*使用电子邮件和密码的本地登录。*

填写：

- 设置令牌；
- 组织名称和 slug；
- 所有者的电子邮件、密码和姓名。

设置流程会创建组织、所有者、`Owner`、`Admin`、`Operator` 和 `Viewer`
权限组，以及 `Default` 摄像头配置。

## 上传第一个视频

生成一个合成片段（测试中不要使用真实素材）：

```bash
./scripts/make_sample.sh /tmp/moving.mp4 20 640x360
```

在 UI 中打开 **视频** 并上传文件。分析会自动开始，进度显示在屏幕上。
完成后，视频会列出检测到的事件。

:::tip
`make_sample.sh` 生成的默认片段是一个暗色场景中移动的白色方块——足以生成
事件并测试复核流程，而无需暴露真实影像。
:::

## 预期结果

- 视频出现在列表中，显示缩略图、时长和事件数量。
- 详情页显示播放器、时间线和事件。
- 每个事件都有中点缩略图、评分以及 **确认** 和 **丢弃** 操作。
- 刷新页面后，分析进度仍然可见。

## 停止与清理

```bash
make local-down    # para os containers e preserva os volumes
make local-reset   # remove containers e volumes (apaga tudo)
make local-logs    # acompanha os logs
```

## 下一步

- [初始设置](/getting-started/initial-setup/)
- [视频与上传](/user-guide/videos/)
- [事件与复核](/user-guide/events/)
