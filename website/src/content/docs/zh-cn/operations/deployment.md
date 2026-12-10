---
title: 生产部署
description: 通过反向代理对外暴露应用，配置 TLS、限制和健康检查。
---

生产环境中，OpenOju 运行在 Kubernetes 上。本指南涵盖 HTTP 暴露层：反向代理、
TLS、上传限制和前端行为。

:::note
通过代理使用 Docker Compose 的路径属于**旧版**方式，仅用于评估。
Kubernetes 请使用 [Helm](/operations/kubernetes/) 和
[部署配置向导](/provisioning/wizard/)。
:::

## 拓扑

```text
Internet
  └─ DNS + TLS (Cloudflare, ALB, GCLB ou ingress-nginx)
       └─ proxy reverso / Ingress
            └─ openoju-api:8000
                 ├─ API FastAPI
                 └─ frontend Angular (SPA fallback)
            openoju-worker (sem porta pública)
            openoju-dispatcher
            openoju-maintenance
```

生产环境中，API 提供 Angular 的静态文件。前端无需单独的 Web 服务器。

## 代理要求

| 项目 | 值 |
|---|---|
| TLS | 必选；会话 Cookie 使用 `Secure` |
| `X-Forwarded-For` / `X-Real-IP` | 保留，用于访问日志和速率限制 |
| `Host` | 保留（URL 签名和 OIDC 重定向） |
| 上传 | `client_max_body_size` 需与最大文件匹配 |
| 超时 | 为大文件上传和长时间下载设置较高值 |
| Range | 允许；播放器使用 `Range` 请求 |

Nginx 示例：

```nginx
server {
  listen 443 ssl;
  server_name openoju.example.com;

  client_max_body_size 2g;
  proxy_read_timeout 3600s;
  proxy_send_timeout 3600s;

  location / {
    proxy_pass http://openoju-api:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

## URL 变量

```bash
OJU_PUBLIC_BASE_URL=https://openoju.example.com
OJU_FRONTEND_BASE_URL=https://openoju.example.com
OJU_CORS_ORIGINS=https://openoju.example.com
OJU_OIDC_REDIRECT_URI=https://openoju.example.com/api/v1/auth/oidc/callback
```

`OJU_PUBLIC_BASE_URL` 用于绝对链接、`og:image` 和重定向。如果配置错误，OIDC
登录会跳回错误的主机。

## Cloudflare Tunnel（旧版）

```yaml
ingress:
  - hostname: openoju.example.com
    service: http://<reverse-proxy>:80
  - service: http_status:404
```

```bash
cloudflared tunnel route dns --overwrite-dns <TUNNEL_ID> openoju.example.com
```

Cloudflare 会限制请求体大小（免费套餐约为 100 MB）。对于更大的文件，UI 使用
分片上传；请保持分块路径启用。

## 边缘安全

- 将 HTTP 重定向到 HTTPS。
- 不要暴露 Worker、Dispatcher 或维护任务。
- 设置完成后限制 `/api/v1/auth/setup`（令牌会被消耗，但端点仍会返回
  `setup_required: false`）。
- 在登录处配置速率限制（`OJU_LOGIN_RATE_LIMIT_*`），多副本时设置
  `OJU_RATE_LIMIT_BACKEND=postgres`。
- 在代理中启用 HSTS。

## 健康检查与验证

```bash
curl -fsS https://openoju.example.com/api/health
```

响应包含 `status`（`ok` 或 `degraded`）和磁盘空间。当媒体卷不可用时状态为
`degraded`；API 不会因此陷入重启循环。

无会话时，`/api/v1/auth/me` 应返回 `401`。流上的 `Range` 请求应返回 `206`。

## 下一步

- [Kubernetes 与 Helm](/operations/kubernetes/)
- [验证](/operations/validation/)
- [备份](/operations/backup/)
