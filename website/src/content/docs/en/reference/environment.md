---
title: Environment variables
description: Reference for OJU_* variables by area.
---

All variables use the `OJU_` prefix. Copy `.env.example` to `.env` and never
commit real values.

## Database and session

| Variable | Default | Description |
|---|---|---|
| `OJU_DATABASE_URL` | — | SQLAlchemy Postgres URL |
| `OJU_SESSION_COOKIE` | `openoju_session` | session cookie name |
| `OJU_SESSION_TTL_HOURS` | `720` | session lifetime |
| `OJU_COOKIE_SECURE` | `true` | requires HTTPS |
| `OJU_CSRF_ENABLED` | `true` | CSRF double-submit |
| `OJU_SETUP_TOKEN` | — | single-use setup token |
| `OJU_SECRET_KEY` | — | signs sessions and API keys (32+ bytes) |
| `OJU_FERNET_KEY` | — | encrypts secrets at rest |

## URL and CORS

| Variable | Default | Description |
|---|---|---|
| `OJU_PUBLIC_BASE_URL` | — | canonical public URL |
| `OJU_FRONTEND_BASE_URL` | empty | OIDC/invitation redirects |
| `OJU_CORS_ORIGINS` | — | allowed origins, comma-separated |

## Paths and import

| Variable | Default | Description |
|---|---|---|
| `OJU_DATA_DIR` | `./data` | data and job logs |
| `OJU_MEDIA_ROOT` | `/srv/openoju` | media root |
| `OJU_WATCH_ORG_SLUG` | empty | watcher organization (empty disables it) |
| `OJU_WATCH_DIR` | `/srv/openoju/inbox` | watched directory |
| `OJU_MEDIA_HOST_DIR` | `/srv/openoju` | host path (Compose) |
| `OJU_IMPORT_HOST_DIR` | `/srv/openoju/import` | import directory |
| `OJU_PROXY_NETWORK` | `proxy` | external proxy network (Compose) |

## Analysis

| Variable | Default | Description |
|---|---|---|
| `OJU_SAMPLE_FPS` | `1.0` | frames per second |
| `OJU_ANALYSIS_WIDTH` | `640` | downscaled frame width |
| `OJU_ENABLE_VAAPI` | `true` | accelerated decode |
| `OJU_VAAPI_DEVICE` | `/dev/dri/renderD128` | VAAPI device |
| `OJU_UPLOAD_MAX_BYTES` | 60 GiB | maximum size per upload |

## Local and S3 storage

| Variable | Default | Description |
|---|---|---|
| `OJU_STORAGE_BACKEND` | `local` | `local`, `s3`, or `azure` |
| `OJU_S3_ENDPOINT` | — | public endpoint (presign) |
| `OJU_S3_INTERNAL_ENDPOINT` | — | internal endpoint (API/worker) |
| `OJU_S3_BUCKET` | `openoju` | bucket |
| `OJU_S3_ACCESS_KEY` | — | access key |
| `OJU_S3_SECRET_KEY` | — | secret key |
| `OJU_S3_REGION` | `us-east-1` | region (`auto` on GCS) |
| `OJU_S3_PART_SIZE` | `16777216` | part size |
| `OJU_S3_CREATE_BUCKET` | `true` | create the bucket on start |
| `OJU_S3_ADDRESSING_STYLE` | `path` | required by GCS/MinIO |
| `OJU_S3_SIGNATURE_VERSION` | `s3v4` | signature |
| `OJU_S3_CHECKSUMS` | `when_required` | avoids checksums on GCS |

## Azure Blob

| Variable | Default | Description |
|---|---|---|
| `OJU_AZURE_STORAGE_ACCOUNT` | — | storage account |
| `OJU_AZURE_STORAGE_CONTAINER` | `openoju-media` | container |
| `OJU_AZURE_STORAGE_ENDPOINT` | empty | empty uses the default endpoint |
| `OJU_AZURE_STORAGE_PUBLIC_ENDPOINT` | empty | public CDN/proxy host |
| `OJU_AZURE_STORAGE_CONNECTION_STRING` | empty | Azurite/dev |
| `OJU_AZURE_STORAGE_ACCOUNT_KEY` | empty | SAS fallback |
| `OJU_AZURE_CREATE_CONTAINER` | `true` | create the container on start |
| `OJU_AZURE_BLOCK_SIZE` | `8388608` | staged upload block |
| `OJU_AZURE_PRESIGN_EXPIRES_S` | `86400` | SAS lifetime |

## OIDC

| Variable | Default | Description |
|---|---|---|
| `OJU_OIDC_ENABLED` | `false` | enables SSO |
| `OJU_OIDC_ISSUER` | — | IdP issuer |
| `OJU_OIDC_CLIENT_ID` | — | client id |
| `OJU_OIDC_CLIENT_SECRET` | — | client secret |
| `OJU_OIDC_REDIRECT_URI` | — | callback |
| `OJU_OIDC_SCOPES` | `openid email profile` | scopes |
| `OJU_OIDC_AUTO_PROVISION` | `false` | creates the user on first login |
| `OJU_OIDC_DEFAULT_GROUP` | `Viewer` | initial group |

## Retention and maintenance

| Variable | Default | Description |
|---|---|---|
| `OJU_RETENTION_MEDIA_DAYS` | `30` | media |
| `OJU_RETENTION_ACCESS_LOG_MONTHS` | `6` | access logs |
| `OJU_RETENTION_AUDIT_MONTHS` | `12` | audit logs |
| `OJU_RETENTION_SESSION_DAYS` | `30` | sessions |
| `OJU_RETENTION_WEBHOOK_DAYS` | `30` | webhook deliveries |
| `OJU_MAINTENANCE_INTERVAL_S` | `3600` | job interval |

## Rate limiting and webhooks

| Variable | Default | Description |
|---|---|---|
| `OJU_RATE_LIMIT_BACKEND` | `memory` | `memory` or `postgres` |
| `OJU_LOGIN_RATE_LIMIT_ATTEMPTS` | `10` | attempts per window |
| `OJU_LOGIN_RATE_LIMIT_WINDOW_S` | `300` | window in seconds |
| `OJU_WEBHOOK_TIMEOUT_S` | `10` | timeout per delivery |
| `OJU_WEBHOOK_MAX_ATTEMPTS` | `6` | attempts |
| `OJU_WEBHOOK_ALLOW_HTTP` | `false` | allows HTTP without TLS |
| `OJU_DISPATCHER_INTERVAL_S` | `10` | dispatcher interval |
| `OJU_DISPATCHER_BATCH_SIZE` | `50` | dispatcher batch |

:::caution
Changing `OJU_SECRET_KEY` invalidates sessions and API keys. Changing
`OJU_FERNET_KEY` makes already stored webhook and IdP secrets unreadable.
:::

## Next steps

- [Security](/security/overview/)
- [Production deployment](/operations/deployment/)
