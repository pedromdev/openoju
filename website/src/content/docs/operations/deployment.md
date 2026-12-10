---
title: Deploy em produção
description: Exponha a aplicação atrás de proxy reverso com TLS, limites e health checks.
---

Em produção o OpenOju roda em Kubernetes. Este guia cobre a camada de exposição
HTTP: proxy reverso, TLS, limites de upload e comportamento do frontend.

:::note
O caminho de Docker Compose atrás de proxy é **legado** e serve para avaliação.
Para Kubernetes use o [Helm](/operations/kubernetes/) e o
[wizard de provisionamento](/provisioning/wizard/).
:::

## Topologia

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

A API serve os estáticos do Angular em produção. Não é necessário um servidor
web separado para o frontend.

## Requisitos do proxy

| Item | Valor |
|---|---|
| TLS | obrigatório; o cookie de sessão usa `Secure` |
| `X-Forwarded-For` / `X-Real-IP` | preservar para access logs e rate limit |
| `Host` | preservar (assinatura de URLs e redirects OIDC) |
| Upload | `client_max_body_size` compatível com o maior arquivo |
| Timeout | alto para uploads grandes e downloads longos |
| Range | permitir; o player usa requisições `Range` |

Exemplo de Nginx:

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

## Variáveis de URL

```bash
OJU_PUBLIC_BASE_URL=https://openoju.example.com
OJU_FRONTEND_BASE_URL=https://openoju.example.com
OJU_CORS_ORIGINS=https://openoju.example.com
OJU_OIDC_REDIRECT_URI=https://openoju.example.com/api/v1/auth/oidc/callback
```

`OJU_PUBLIC_BASE_URL` é usado em links absolutos, `og:image` e redirects. Se ele
estiver errado, o login OIDC volta para o host errado.

## Cloudflare Tunnel (legado)

```yaml
ingress:
  - hostname: openoju.example.com
    service: http://<reverse-proxy>:80
  - service: http_status:404
```

```bash
cloudflared tunnel route dns --overwrite-dns <TUNNEL_ID> openoju.example.com
```

O Cloudflare limita o corpo de requisição (cerca de 100 MB no plano free). Para
arquivos maiores, a UI usa upload em partes; mantenha o caminho de chunks
habilitado.

## Segurança de borda

- Redirecione HTTP para HTTPS.
- Não exponha o worker, o dispatcher ou o maintenance.
- Restrinja `/api/v1/auth/setup` após o setup (o token é consumido, mas o
  endpoint continua respondendo `setup_required: false`).
- Configure rate limit no login (`OJU_LOGIN_RATE_LIMIT_*`) e, em múltiplas
  réplicas, `OJU_RATE_LIMIT_BACKEND=postgres`.
- Habilite HSTS no proxy.

## Health e validação

```bash
curl -fsS https://openoju.example.com/api/health
```

A resposta inclui `status` (`ok` ou `degraded`) e espaço em disco. `degraded`
acontece quando o volume de mídia está indisponível; a API não entra em loop de
restart por causa disso.

Sem sessão, `/api/v1/auth/me` deve responder `401`. Uma requisição `Range` no
stream deve responder `206`.

## Próximos passos

- [Kubernetes e Helm](/operations/kubernetes/)
- [Validação](/operations/validation/)
- [Backup](/operations/backup/)
