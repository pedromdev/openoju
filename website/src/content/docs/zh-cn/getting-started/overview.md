---
title: 概述
description: OpenOju 是什么、已实现哪些功能，以及各部分如何协同工作。
---

**OpenOju** 是一个自托管、开源平台，用于接收安防摄像头视频、异步检测移动并
在 UI 中复核事件。应用支持多组织，专为处理敏感数据而设计：不透明会话、按组织
隔离、审计日志、可配置保留策略以及 LGPD/《巴西互联网公民权利框架》相关流程。

> **关于名称** — *Ojú* 是约鲁巴语中表示“眼睛”或“脸”的词。该名称是对细致观察
> 这一理念的文化引用，与 orixás 或宗教活动无关。

## 你将获得什么

### 目录与分析

- 通过 UI 进行 multipart 上传，并支持大文件分片上传。
- 按媒体目录内的路径/文件夹导入，并按**组织**通过 SHA-256 去重。
- 生成 MP4 代理文件，以便在浏览器中播放。
- 使用 OpenCV 进行移动分析：MOG2 + 帧间差分、按摄像头配置的掩码、
  全局亮度变化抑制以及带迟滞的时间聚合。
- Postgres 中的任务队列、专用 Worker 和实时进度（SSE）。
- 事件包含中点缩略图、短片段、评分和复核（确认/丢弃）。
- 事务性 Outbox 用于 `event.created`、`analysis.completed` 和
  `analysis.failed`，并配有签名 Webhook 的 Dispatcher。

### 身份、租户与安全

- Postgres，配备专用数据库和角色。
- 不透明会话，使用 `HttpOnly`、`Secure` 和 `SameSite=Lax` Cookie；CSRF
  双重提交防护。
- 密码使用 Argon2id。
- 初始设置由 `OJU_SETUP_TOKEN` 保护，包含组织、所有者、默认权限组和
  `Default` 配置。
- 本地权限组：`Owner`、`Admin`、`Operator`、`Viewer` 以及自定义组。
  IdP 的 Claims **不会**授予权限。
- API key 格式为 `oju_<prefix>_<secret>`，使用 HMAC-SHA256 哈希，支持作用域、
  过期和吊销。
- 所有目录路由都限定在 `/api/v1/orgs/{slug}` 下，其他组织的资源返回 404。
- 管理操作记录审计日志；查看、流式播放、下载和删除记录访问日志。

### 运维

- MinIO/S3，支持 multipart 预签名和通过签名 URL 播放；为 Azure Blob 提供
  原生后端。
- Webhook Dispatcher，支持 HMAC、重试/退避和 SSRF 防护。
- 维护任务可清理媒体、元数据、日志和会话的保留数据。
- 法律保留和 DSR，提供按组织划分的公开表单。
- 加固的 Helm Chart、面向 AWS/GCP/Azure/Magalu 的 Terraform 栈以及
  部署配置向导。
- Apache-2.0 许可证，合规模板见
  [安全与 LGPD](/security/overview/)。

## 工作原理

```text
navegador / API key
        │
        ▼
   API (FastAPI) ──► Postgres (catálogo, fila, outbox)
        │                    │
        │                    ▼
        │              worker (OpenCV)
        │                    │
        ▼                    ▼
  object storage ◄──── proxy, thumbnails, clipes
        │
        ▼
  UI Angular (vídeos, eventos, revisão, admin)
```

1. 视频通过上传或导入进入系统，并写入存储。
2. 任务被加入 Postgres 队列。
3. Worker 下载视频、生成代理文件并运行分析。
4. 事件、缩略图和片段被持久化；进度通过 SSE 推送。
5. UI 允许复核、确认或丢弃事件；Dispatcher 负责投递 Webhook。

## 要求

| 场景 | 要求 |
|---|---|
| 本地评估 | Docker 和 Docker Compose；脚本需要 Python 3.12 |
| 开发 | Python 3.12+、Node.js 24+、FFmpeg |
| 生产 | Kubernetes、Postgres 16、S3 兼容对象存储或 Azure Blob |

不依赖 GPU：VAAPI 为可选功能，并可回退到 CPU。

## 已知限制

- 默认不提供人脸识别、生物识别或音频采集。
- SQLite 仅存在于测试套件中；生产环境使用 Postgres。
- 根目录的 `docker-compose.yml` 是开发环境：生产环境使用 Kubernetes。
- 媒体静态加密（LUKS/SSE）由部署方负责，并已记录为
  [RIPD](/security/ripd/) 中的待办事项。

## 下一步

- [Docker 快速入门](/getting-started/quickstart/)
- [初始设置](/getting-started/initial-setup/)
- [架构](/reference/architecture/)
- [Kubernetes 部署配置](/provisioning/overview/)
