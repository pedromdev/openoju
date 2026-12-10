---
title: Variáveis de ambiente
description: Referência das variáveis OJU_* por área.
---

Todas as variáveis usam o prefixo `OJU_`. Copie `.env.example` para `.env` e
nunca versione valores reais.

## Banco e sessão

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_DATABASE_URL` | — | URL SQLAlchemy do Postgres |
| `OJU_SESSION_COOKIE` | `openoju_session` | nome do cookie de sessão |
| `OJU_SESSION_TTL_HOURS` | `720` | validade da sessão |
| `OJU_COOKIE_SECURE` | `true` | exige HTTPS |
| `OJU_CSRF_ENABLED` | `true` | CSRF double-submit |
| `OJU_SETUP_TOKEN` | — | token de uso único do setup |
| `OJU_SECRET_KEY` | — | assina sessões e API keys (32+ bytes) |
| `OJU_FERNET_KEY` | — | criptografa segredos em repouso |

## URL e CORS

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_PUBLIC_BASE_URL` | — | URL pública canônica |
| `OJU_FRONTEND_BASE_URL` | vazio | redirects de OIDC/convite |
| `OJU_CORS_ORIGINS` | — | origens permitidas, separadas por vírgula |

## Caminhos e importação

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_DATA_DIR` | `./data` | dados e logs de job |
| `OJU_MEDIA_ROOT` | `/srv/openoju` | raiz da mídia |
| `OJU_WATCH_ORG_SLUG` | vazio | organização do watcher (vazio desliga) |
| `OJU_WATCH_DIR` | `/srv/openoju/inbox` | diretório observado |
| `OJU_MEDIA_HOST_DIR` | `/srv/openoju` | caminho no host (Compose) |
| `OJU_IMPORT_HOST_DIR` | `/srv/openoju/import` | diretório de importação |
| `OJU_PROXY_NETWORK` | `proxy` | rede externa do proxy (Compose) |

## Análise

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_SAMPLE_FPS` | `1.0` | frames por segundo |
| `OJU_ANALYSIS_WIDTH` | `640` | largura do frame reduzido |
| `OJU_ENABLE_VAAPI` | `true` | decode acelerado |
| `OJU_VAAPI_DEVICE` | `/dev/dri/renderD128` | device VAAPI |
| `OJU_UPLOAD_MAX_BYTES` | 60 GiB | tamanho máximo por upload |

## Storage local e S3

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_STORAGE_BACKEND` | `local` | `local`, `s3` ou `azure` |
| `OJU_S3_ENDPOINT` | — | endpoint público (presign) |
| `OJU_S3_INTERNAL_ENDPOINT` | — | endpoint interno (API/worker) |
| `OJU_S3_BUCKET` | `openoju` | bucket |
| `OJU_S3_ACCESS_KEY` | — | access key |
| `OJU_S3_SECRET_KEY` | — | secret key |
| `OJU_S3_REGION` | `us-east-1` | região (`auto` no GCS) |
| `OJU_S3_PART_SIZE` | `16777216` | tamanho de parte |
| `OJU_S3_CREATE_BUCKET` | `true` | criar bucket no start |
| `OJU_S3_ADDRESSING_STYLE` | `path` | exigido por GCS/MinIO |
| `OJU_S3_SIGNATURE_VERSION` | `s3v4` | assinatura |
| `OJU_S3_CHECKSUMS` | `when_required` | evita checksums no GCS |

## Azure Blob

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_AZURE_STORAGE_ACCOUNT` | — | storage account |
| `OJU_AZURE_STORAGE_CONTAINER` | `openoju-media` | container |
| `OJU_AZURE_STORAGE_ENDPOINT` | vazio | vazio usa o endpoint padrão |
| `OJU_AZURE_STORAGE_PUBLIC_ENDPOINT` | vazio | host público de CDN/proxy |
| `OJU_AZURE_STORAGE_CONNECTION_STRING` | vazio | Azurite/dev |
| `OJU_AZURE_STORAGE_ACCOUNT_KEY` | vazio | fallback de SAS |
| `OJU_AZURE_CREATE_CONTAINER` | `true` | criar container no start |
| `OJU_AZURE_BLOCK_SIZE` | `8388608` | bloco do staged upload |
| `OJU_AZURE_PRESIGN_EXPIRES_S` | `86400` | validade do SAS |

## OIDC

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_OIDC_ENABLED` | `false` | habilita SSO |
| `OJU_OIDC_ISSUER` | — | issuer do IdP |
| `OJU_OIDC_CLIENT_ID` | — | client id |
| `OJU_OIDC_CLIENT_SECRET` | — | client secret |
| `OJU_OIDC_REDIRECT_URI` | — | callback |
| `OJU_OIDC_SCOPES` | `openid email profile` | escopos |
| `OJU_OIDC_AUTO_PROVISION` | `false` | cria usuário no primeiro login |
| `OJU_OIDC_DEFAULT_GROUP` | `Viewer` | grupo inicial |

## Retenção e maintenance

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_RETENTION_MEDIA_DAYS` | `30` | mídia |
| `OJU_RETENTION_ACCESS_LOG_MONTHS` | `6` | access logs |
| `OJU_RETENTION_AUDIT_MONTHS` | `12` | audit logs |
| `OJU_RETENTION_SESSION_DAYS` | `30` | sessões |
| `OJU_RETENTION_WEBHOOK_DAYS` | `30` | entregas de webhook |
| `OJU_MAINTENANCE_INTERVAL_S` | `3600` | intervalo do job |

## Rate limit e webhooks

| Variável | Padrão | Descrição |
|---|---|---|
| `OJU_RATE_LIMIT_BACKEND` | `memory` | `memory` ou `postgres` |
| `OJU_LOGIN_RATE_LIMIT_ATTEMPTS` | `10` | tentativas por janela |
| `OJU_LOGIN_RATE_LIMIT_WINDOW_S` | `300` | janela em segundos |
| `OJU_WEBHOOK_TIMEOUT_S` | `10` | timeout por entrega |
| `OJU_WEBHOOK_MAX_ATTEMPTS` | `6` | tentativas |
| `OJU_WEBHOOK_ALLOW_HTTP` | `false` | permite HTTP sem TLS |
| `OJU_DISPATCHER_INTERVAL_S` | `10` | intervalo do dispatcher |
| `OJU_DISPATCHER_BATCH_SIZE` | `50` | lote do dispatcher |

:::caution
Trocar `OJU_SECRET_KEY` invalida sessões e API keys. Trocar `OJU_FERNET_KEY`
torna ilegíveis os segredos de webhook e IdP já gravados.
:::

## Próximos passos

- [Segurança](/security/overview/)
- [Deploy em produção](/operations/deployment/)
