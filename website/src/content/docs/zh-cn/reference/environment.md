---
title: 环境变量
description: 按领域划分的 OJU_* 变量参考。
---

所有变量均使用 `OJU_` 前缀。将 `.env.example` 复制为 `.env`，切勿将真实值
纳入版本控制。

## 数据库与会话

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_DATABASE_URL` | — | Postgres 的 SQLAlchemy URL |
| `OJU_SESSION_COOKIE` | `openoju_session` | 会话 Cookie 名称 |
| `OJU_SESSION_TTL_HOURS` | `720` | 会话有效期 |
| `OJU_COOKIE_SECURE` | `true` | 要求 HTTPS |
| `OJU_CSRF_ENABLED` | `true` | CSRF 双重提交 |
| `OJU_SETUP_TOKEN` | — | 初始设置的一次性令牌 |
| `OJU_SECRET_KEY` | — | 签发会话和 API key（32+ 字节） |
| `OJU_FERNET_KEY` | — | 静态加密密钥 |

## URL 与 CORS

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_PUBLIC_BASE_URL` | — | 规范公开 URL |
| `OJU_FRONTEND_BASE_URL` | 空 | OIDC/邀请重定向 |
| `OJU_CORS_ORIGINS` | — | 允许的来源，以逗号分隔 |

## 路径与导入

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_DATA_DIR` | `./data` | 数据和任务日志 |
| `OJU_MEDIA_ROOT` | `/srv/openoju` | 媒体根目录 |
| `OJU_WATCH_ORG_SLUG` | 空 | 监视器的组织（留空则禁用） |
| `OJU_WATCH_DIR` | `/srv/openoju/inbox` | 监视目录 |
| `OJU_MEDIA_HOST_DIR` | `/srv/openoju` | 主机路径（Compose） |
| `OJU_IMPORT_HOST_DIR` | `/srv/openoju/import` | 导入目录 |
| `OJU_PROXY_NETWORK` | `proxy` | 代理的外部网络（Compose） |

## 分析

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_SAMPLE_FPS` | `1.0` | 每秒帧数 |
| `OJU_ANALYSIS_WIDTH` | `640` | 缩小帧的宽度 |
| `OJU_ENABLE_VAAPI` | `true` | 硬件加速解码 |
| `OJU_VAAPI_DEVICE` | `/dev/dri/renderD128` | VAAPI 设备 |
| `OJU_UPLOAD_MAX_BYTES` | 60 GiB | 单次上传的最大大小 |

## 本地存储与 S3

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_STORAGE_BACKEND` | `local` | `local`、`s3` 或 `azure` |
| `OJU_S3_ENDPOINT` | — | 公开端点（预签名） |
| `OJU_S3_INTERNAL_ENDPOINT` | — | 内部端点（API/Worker） |
| `OJU_S3_BUCKET` | `openoju` | 存储桶 |
| `OJU_S3_ACCESS_KEY` | — | 访问密钥 |
| `OJU_S3_SECRET_KEY` | — | 密钥 |
| `OJU_S3_REGION` | `us-east-1` | 区域（GCS 中使用 `auto`） |
| `OJU_S3_PART_SIZE` | `16777216` | 分片大小 |
| `OJU_S3_CREATE_BUCKET` | `true` | 启动时创建存储桶 |
| `OJU_S3_ADDRESSING_STYLE` | `path` | GCS/MinIO 要求 |
| `OJU_S3_SIGNATURE_VERSION` | `s3v4` | 签名 |
| `OJU_S3_CHECKSUMS` | `when_required` | 在 GCS 中避免校验和 |

## Azure Blob

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_AZURE_STORAGE_ACCOUNT` | — | 存储账户 |
| `OJU_AZURE_STORAGE_CONTAINER` | `openoju-media` | 容器 |
| `OJU_AZURE_STORAGE_ENDPOINT` | 空 | 留空则使用默认端点 |
| `OJU_AZURE_STORAGE_PUBLIC_ENDPOINT` | 空 | CDN/代理的公开主机 |
| `OJU_AZURE_STORAGE_CONNECTION_STRING` | 空 | Azurite/开发 |
| `OJU_AZURE_STORAGE_ACCOUNT_KEY` | 空 | SAS 回退 |
| `OJU_AZURE_CREATE_CONTAINER` | `true` | 启动时创建容器 |
| `OJU_AZURE_BLOCK_SIZE` | `8388608` | staged 上传的块大小 |
| `OJU_AZURE_PRESIGN_EXPIRES_S` | `86400` | SAS 有效期 |

## OIDC

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_OIDC_ENABLED` | `false` | 启用 SSO |
| `OJU_OIDC_ISSUER` | — | IdP 的 issuer |
| `OJU_OIDC_CLIENT_ID` | — | 客户端 ID |
| `OJU_OIDC_CLIENT_SECRET` | — | 客户端密钥 |
| `OJU_OIDC_REDIRECT_URI` | — | 回调 |
| `OJU_OIDC_SCOPES` | `openid email profile` | 作用域 |
| `OJU_OIDC_AUTO_PROVISION` | `false` | 首次登录时创建用户 |
| `OJU_OIDC_DEFAULT_GROUP` | `Viewer` | 初始权限组 |

## 保留与维护

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_RETENTION_MEDIA_DAYS` | `30` | 媒体 |
| `OJU_RETENTION_ACCESS_LOG_MONTHS` | `6` | 访问日志 |
| `OJU_RETENTION_AUDIT_MONTHS` | `12` | 审计日志 |
| `OJU_RETENTION_SESSION_DAYS` | `30` | 会话 |
| `OJU_RETENTION_WEBHOOK_DAYS` | `30` | Webhook 投递 |
| `OJU_MAINTENANCE_INTERVAL_S` | `3600` | 任务间隔 |

## 速率限制与 Webhook

| 变量 | 默认值 | 描述 |
|---|---|---|
| `OJU_RATE_LIMIT_BACKEND` | `memory` | `memory` 或 `postgres` |
| `OJU_LOGIN_RATE_LIMIT_ATTEMPTS` | `10` | 每个窗口的尝试次数 |
| `OJU_LOGIN_RATE_LIMIT_WINDOW_S` | `300` | 窗口秒数 |
| `OJU_WEBHOOK_TIMEOUT_S` | `10` | 每次投递的超时 |
| `OJU_WEBHOOK_MAX_ATTEMPTS` | `6` | 尝试次数 |
| `OJU_WEBHOOK_ALLOW_HTTP` | `false` | 允许无 TLS 的 HTTP |
| `OJU_DISPATCHER_INTERVAL_S` | `10` | Dispatcher 间隔 |
| `OJU_DISPATCHER_BATCH_SIZE` | `50` | Dispatcher 批大小 |

:::caution
更换 `OJU_SECRET_KEY` 会使会话和 API key 失效。更换 `OJU_FERNET_KEY` 会使
已写入的 Webhook 和 IdP 密钥无法读取。
:::

## 下一步

- [安全](/security/overview/)
- [生产部署](/operations/deployment/)
