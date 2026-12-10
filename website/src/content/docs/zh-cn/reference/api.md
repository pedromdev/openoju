---
title: HTTP API
description: 认证、按组织作用域和主要路由。
---

API 基于 FastAPI，并在以下位置提供 OpenAPI：

| 资源 | URL |
|---|---|
| Swagger UI | `/docs` |
| ReDoc | `/redoc` |
| OpenAPI JSON | `/openapi.json` |

发布 SPA 后，这些路由仍由 API 提供（Angular 的 fallback 会有意排除它们）。

## 认证

### 会话

浏览器请求使用 `openoju_session` Cookie。修改状态的方法要求 `X-CSRF-Token`
请求头携带 `openoju_csrf` Cookie 的值（双重提交）。

### API key

机器路由使用：

```http
Authorization: Bearer oju_<prefix>_<secret>
```

组织由凭据隐式确定。请求体中的 `organization_id` 会被忽略。作用域：
`ingest:write`、`videos:read`、`events:read`、`profiles:read`。

## 按组织划分作用域

所有目录路由位于：

```text
/api/v1/orgs/{slug}/...
```

其他组织的资源返回 **404**。隔离由测试验证，不依赖前端。

## 主要路由

| 方法 | 路由 | 描述 |
|---|---|---|
| GET | `/api/health` | 健康和磁盘空间 |
| GET | `/api/v1/auth/setup/status` | 是否需要初始设置？ |
| POST | `/api/v1/auth/setup` | 使用令牌进行初始设置 |
| POST | `/api/v1/auth/login` | 本地登录 |
| POST | `/api/v1/auth/logout` | 吊销会话 |
| POST | `/api/v1/auth/logout-all` | 吊销所有会话 |
| GET | `/api/v1/auth/me` | 用户、当前组织和权限 |
| POST | `/api/v1/auth/switch-organization` | 切换当前组织 |
| GET | `/api/v1/organizations` | 用户所属组织 |
| GET | `/api/v1/orgs/{slug}/videos` | 目录 |
| POST | `/api/v1/orgs/{slug}/videos/upload` | multipart 上传 |
| POST | `/api/v1/orgs/{slug}/uploads/init` | 启动分片上传 |
| PUT | `/api/v1/orgs/{slug}/uploads/{id}/parts/{n}` | 上传一个分片 |
| POST | `/api/v1/orgs/{slug}/uploads/{id}/complete` | 完成上传 |
| POST | `/api/v1/orgs/{slug}/videos/import` | 按路径导入 |
| DELETE | `/api/v1/orgs/{slug}/videos/{id}` | 删除视频和媒体 |
| POST | `/api/v1/orgs/{slug}/videos/bulk-delete` | 批量删除 |
| POST | `/api/v1/orgs/{slug}/videos/{id}/analyze` | 重新入队 |
| GET | `/api/v1/orgs/{slug}/videos/{id}/stream` | 支持 `Range` 的代理 |
| GET | `/api/v1/orgs/{slug}/jobs/{id}/events` | 进度 SSE |
| PATCH | `/api/v1/orgs/{slug}/events/{id}` | 复核 |
| GET/POST/PUT/DELETE | `/api/v1/orgs/{slug}/profiles` | 摄像头配置 |
| GET/POST | `/api/v1/orgs/{slug}/members` | 成员和邀请 |
| GET/POST/PUT | `/api/v1/orgs/{slug}/groups` | 权限组和权限 |
| GET/POST/DELETE | `/api/v1/orgs/{slug}/api-keys` | API key |
| GET | `/api/v1/orgs/{slug}/audit` | 审计日志 |
| POST | `/api/v1/ingest/uploads` | 通过 API key 上传 |
| POST | `/api/v1/ingest/batches` | 接入批次 |

## 错误

| 状态码 | 含义 |
|---|---|
| `400` | 无效的请求体 |
| `401` | 无会话或凭据无效 |
| `403` | 缺少权限 |
| `404` | 资源不存在**或属于其他组织** |
| `409` | 状态冲突（例如名称重复） |
| `413` | 上传超过限制 |
| `429` | 登录速率限制 |

错误遵循 FastAPI 的标准格式（`detail`），当错误来自应用时，消息为葡萄牙语。

## 机器接入

```bash
# 1. inicia o upload
curl -X POST https://openoju.example.com/api/v1/ingest/uploads \
  -H "Authorization: Bearer $OJU_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"filename":"portaria.mp4","size":12345678}'

# 2. envia as partes nas URLs retornadas e conclui
curl -X POST https://openoju.example.com/api/v1/ingest/uploads/$ID/complete \
  -H "Authorization: Bearer $OJU_API_KEY"
```

SHA-256 去重仍然有效：重新上传同一文件会返回已有视频和任务。

## 版本管理

- 路由位于 `/api/v1` 下。
- 不兼容变更需要新的主版本。
- 环境变量变更记录在[变更日志](/project/changelog/)中。

## 下一步

- [Webhook](/reference/webhooks/)
- [架构](/reference/architecture/)
