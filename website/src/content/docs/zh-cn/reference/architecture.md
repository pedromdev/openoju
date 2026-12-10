---
title: 架构
description: 组件、任务队列、Outbox 和信任边界。
---

## 组件

```text
┌──────────────┐      ┌─────────────────────┐
│  navegador   │─────▶│ API (FastAPI)       │
│  / API key   │      │  ├─ SPA Angular     │
└──────────────┘      │  ├─ sessão + CSRF   │
                      │  └─ SSE de progresso│
                      └───────┬─────────────┘
                              │
              ┌───────────────┼────────────────┐
              ▼               ▼                ▼
       ┌────────────┐  ┌────────────┐  ┌──────────────┐
       │ Postgres   │  │ object     │  │ worker       │
       │ catálogo,  │  │ storage    │  │ (OpenCV)     │
       │ fila,      │  │ mídia,     │  └──────┬───────┘
       │ outbox     │  │ logs       │         │
       └─────┬──────┘  └────────────┘         │
             │                               │
             ▼                               ▼
       ┌────────────┐                  ┌────────────┐
       │ dispatcher │                  │maintenance │
       │ webhooks   │                  │ retenção   │
       └────────────┘                  └────────────┘
```

| 组件 | 职责 |
|---|---|
| API | 认证、CRUD、上传、SSE、播放、静态文件 |
| Worker | 分析、代理、缩略图、片段、任务日志 |
| Dispatcher | Outbox fan-out 和 Webhook 投递 |
| Maintenance | 媒体、元数据、日志和会话的保留 |
| Postgres | 目录、队列（`SKIP LOCKED`）、Outbox、审计 |
| Object storage | 媒体、产物和任务日志 |

## 分析流程

1. API 校验并保存视频；计算 SHA-256 并按组织去重。
2. 任务被插入 Postgres 队列。
3. Worker 使用 `SELECT ... FOR UPDATE SKIP LOCKED` 预留任务。
4. 下载视频（或使用本地文件），生成 MP4 代理并采样帧。
5. 应用掩码、MOG2、帧间差分和亮度过滤器。
6. 聚合事件，写入缩略图/片段并更新视频。
7. 在同一事务中向 Outbox 发出 `event.created` 和 `analysis.completed`。
8. Dispatcher 使用 HMAC 和退避投递 Webhook。
9. API 提供结果；前端通过 SSE 接收进度。

## 为什么使用 Outbox

在同一事务中写入领域事件和 Outbox 记录，可确保 **at-least-once**，即使
Dispatcher 崩溃也不会丢失事件。消费者应按 `id`/`X-Camera-Delivery` 去重。

## 为什么使用 `SKIP LOCKED`

允许运行多个 Worker，无需外部 Broker，也不会重复处理任务。队列与目录一起
存放在 Postgres 中——少一个需要运维的组件。

## 存储

- `local`：API 和 Worker 需要共享卷。
- `s3`：直接上传到存储桶，使用预签名，任务日志写入对象存储。
- `azure`：staged blocks 和 SAS；在 AKS 中使用 Workload Identity。

没有 RWX 时，请使用 `media.mode=emptyDir` 和远程存储。任务日志发布到存储桶，
以便任意副本读取。

## 信任边界

| 边界 | 控制 |
|---|---|
| Internet → API | TLS、速率限制、会话/CSRF 或 API key |
| API → Postgres | 专用角色、按组织限定查询 |
| API/worker → storage | 短期凭据或工作负载角色 |
| 组织 A → B | 按 slug 限定作用域、跨租户 404、测试 |
| Webhook → 目标 | HMAC、SSRF 防护、HTTPS |
| 操作员 → 数据 | 本地权限组、审计/访问日志 |

## 决策

- 迁移在 Hook Job 中执行，而非 API 启动时。
- SQLite 仅用于测试；生产环境使用 Postgres。
- IdP 的 Claims 不会授予权限。
- Webhook 事件为保持兼容性保留 `X-Camera-*` 请求头。

## 下一步

- [HTTP API](/reference/api/)
- [安全](/security/overview/)
