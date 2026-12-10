---
title: 视频与上传
description: 安全地上传、导入、去重和删除视频。
---

**视频**页面是组织的目录。每个条目代表一个视频文件及其移动分析结果。

:::note
OpenOju 界面目前仅提供葡萄牙语版本。本页截图显示的是葡萄牙语界面。
:::

![带缩略图和事件数量的视频列表](/screens/videos-list.png)

*视频列表，显示缩略图、时长和检测到的事件。*

## 接入方式

| 方式 | 用途 | 认证 |
|---|---|---|
| 通过 UI 上传 | 本地文件，单个或多个 | 会话 + CSRF |
| 分片上传 | 大文件，支持断点续传 | 会话 + CSRF |
| 按路径导入 | 媒体目录中已有的批量文件 | 会话 + `videos.upload` 权限 |
| 接入 API | 机器流水线 | API key `ingest:write` |

### 通过 UI 上传

1. 打开 **视频** 并点击 **上传**。
2. 选择一个或多个文件。
3. 可选：选择一个[摄像头配置](/user-guide/camera-profiles/)。
4. 查看进度；分析会自动加入队列。

超过分片大小限制的文件会使用分块上传，并按分片重试。全局限制为
`OJU_UPLOAD_MAX_BYTES`（默认 60 GiB），分片大小由 `OJU_S3_PART_SIZE`
决定。

![移动端屏幕上的视频列表](/screens/videos-list-mobile.png)

*在小屏幕上，卡片会重排为单列。*

### 按路径导入

当部署方在主机上挂载导入目录时，UI 可以导入已有文件，而无需通过浏览器
复制。需要：

- API 和 Worker 均可访问 `OJU_MEDIA_ROOT`；
- `OJU_IMPORT_HOST_DIR` 指向导入目录；
- `videos.upload` 权限。

在自包含的本地 Compose 环境中，按路径导入被有意禁用；请使用 UI 上传。

## 去重

OpenOju 计算内容的 SHA-256，并**按组织**去重。重新上传同一文件会返回已有
视频和任务，而不是创建重复项。这适用于 multipart 上传、分块上传和通过
API key 的接入。

:::note
去重按组织进行：两个组织可以拥有同一文件，而不会共享元数据、存储或事件。
:::

## 代理与原始文件

- **原始文件**会被保留，以便重新处理。
- 生成 **MP4 代理**用于浏览器播放。
- 分析优先使用代理文件，必要时回退到原始文件。

API 流支持 `Range`，因此播放器可以跳转而无需下载整个文件。在 S3 存储中，
播放使用签名 URL。

## 删除视频

删除需要 `videos.manage` 权限，并会移除：

- 视频及相关事件；
- 缩略图、片段和代理文件；
- 存储中的对象。

可以通过多选批量删除。正在分析或处于**法律保留**状态的视频不会被删除；
UI 会按条目说明原因。

:::caution
删除是永久性的，没有回收站。如需保留证据，请在任何清理操作之前应用法律保留。
:::

## 存储

| 后端 | `OJU_STORAGE_BACKEND` | 说明 |
|---|---|---|
| 本地 | `local` | 需要 API 与 Worker 之间共享卷 |
| S3 兼容 | `s3` | MinIO、AWS S3、GCS interop、Magalu |
| Azure Blob | `azure` | 原生后端，在 AKS 中使用 Workload Identity |

使用 S3/Azure 时，上传通过签名 URL 直接写入存储桶，任务日志写入对象存储，
从而支持多个 API 副本。

## 限制与配额

- 单次上传的最大大小：`OJU_UPLOAD_MAX_BYTES`。
- S3 multipart 的最小分片：5 MiB（最后一片除外）。
- 媒体保留：`OJU_RETENTION_MEDIA_DAYS`（默认 30 天）。
- 未完成的上传会话由维护任务清理。

## 下一步

- [事件与复核](/user-guide/events/)
- [摄像头配置](/user-guide/camera-profiles/)
- [保留与丢弃](/security/retention/)
