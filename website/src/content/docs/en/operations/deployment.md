---
title: Production deployment
description: Expose the application behind a reverse proxy with TLS, limits, and health checks.
---

In production, OpenOju runs on Kubernetes. This guide covers the HTTP exposure
layer: reverse proxy, TLS, upload limits, and frontend behavior.

:::note
The Docker Compose path behind a proxy is **legacy** and intended for
evaluation. For Kubernetes, use [Helm](/operations/kubernetes/) and the
[provisioning wizard](/provisioning/wizard/).
:::

## Topology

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

The API serves the Angular static files in production. No separate web server is
needed for the frontend.

## Proxy requirements

| Item | Value |
|---|---|
| TLS | mandatory; the session cookie uses `Secure` |
| `X-Forwarded-For` / `X-Real-IP` | preserve for access logs and rate limiting |
| `Host` | preserve (URL signing and OIDC redirects) |
| Upload | `client_max_body_size` compatible with the largest file |
| Timeout | high for large uploads and long downloads |
| Range | allow; the player uses `Range` requests |

Nginx example:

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

## URL variables

```bash
OJU_PUBLIC_BASE_URL=https://openoju.example.com
OJU_FRONTEND_BASE_URL=https://openoju.example.com
OJU_CORS_ORIGINS=https://openoju.example.com
OJU_OIDC_REDIRECT_URI=https://openoju.example.com/api/v1/auth/oidc/callback
```

`OJU_PUBLIC_BASE_URL` is used in absolute links, `og:image`, and redirects. If it
is wrong, OIDC login returns to the wrong host.

## Cloudflare Tunnel (legacy)

```yaml
ingress:
  - hostname: openoju.example.com
    service: http://<reverse-proxy>:80
  - service: http_status:404
```

```bash
cloudflared tunnel route dns --overwrite-dns <TUNNEL_ID> openoju.example.com
```

Cloudflare limits request bodies (about 100 MB on the free plan). For larger
files, the UI uses multipart upload; keep the chunked path enabled.

## Edge security

- Redirect HTTP to HTTPS.
- Do not expose the worker, dispatcher, or maintenance.
- Restrict `/api/v1/auth/setup` after setup (the token is consumed, but the
  endpoint keeps responding with `setup_required: false`).
- Configure rate limiting on login (`OJU_LOGIN_RATE_LIMIT_*`) and, across multiple
  replicas, `OJU_RATE_LIMIT_BACKEND=postgres`.
- Enable HSTS on the proxy.

## Health and validation

```bash
curl -fsS https://openoju.example.com/api/health
```

The response includes `status` (`ok` or `degraded`) and disk space. `degraded`
happens when the media volume is unavailable; the API does not enter a restart
loop because of it.

Without a session, `/api/v1/auth/me` must return `401`. A `Range` request on the
stream must return `206`.

## Next steps

- [Kubernetes and Helm](/operations/kubernetes/)
- [Validation](/operations/validation/)
- [Backup](/operations/backup/)
