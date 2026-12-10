---
title: HTTP API
description: Authentication, per-organization scoping, and main routes.
---

The API is FastAPI-based and exposes OpenAPI at:

| Resource | URL |
|---|---|
| Swagger UI | `/docs` |
| ReDoc | `/redoc` |
| OpenAPI JSON | `/openapi.json` |

With the SPA published, these routes continue to be served by the API (the Angular
fallback excludes them on purpose).

## Authentication

### Session

Browser requests use the `openoju_session` cookie. State-changing methods require
the `X-CSRF-Token` header with the value of the `openoju_csrf` cookie
(double-submit).

### API key

Machine routes use:

```http
Authorization: Bearer oju_<prefix>_<secret>
```

The organization is implicit in the credential. `organization_id` in the body is
ignored. Scopes: `ingest:write`, `videos:read`, `events:read`, `profiles:read`.

## Per-organization scoping

All catalog routes live under:

```text
/api/v1/orgs/{slug}/...
```

Resources from another organization return **404**. Isolation is validated by
tests and does not depend on the frontend.

## Main routes

| Method | Route | Description |
|---|---|---|
| GET | `/api/health` | health and disk space |
| GET | `/api/v1/auth/setup/status` | setup pending? |
| POST | `/api/v1/auth/setup` | initial setup with token |
| POST | `/api/v1/auth/login` | local login |
| POST | `/api/v1/auth/logout` | revokes the session |
| POST | `/api/v1/auth/logout-all` | revokes all sessions |
| GET | `/api/v1/auth/me` | user, active org, and permissions |
| POST | `/api/v1/auth/switch-organization` | switches the active org |
| GET | `/api/v1/organizations` | the user's organizations |
| GET | `/api/v1/orgs/{slug}/videos` | catalog |
| POST | `/api/v1/orgs/{slug}/videos/upload` | multipart upload |
| POST | `/api/v1/orgs/{slug}/uploads/init` | starts a multipart upload |
| PUT | `/api/v1/orgs/{slug}/uploads/{id}/parts/{n}` | uploads one part |
| POST | `/api/v1/orgs/{slug}/uploads/{id}/complete` | completes the upload |
| POST | `/api/v1/orgs/{slug}/videos/import` | import by path |
| DELETE | `/api/v1/orgs/{slug}/videos/{id}` | deletes the video and media |
| POST | `/api/v1/orgs/{slug}/videos/bulk-delete` | bulk deletion |
| POST | `/api/v1/orgs/{slug}/videos/{id}/analyze` | requeues |
| GET | `/api/v1/orgs/{slug}/videos/{id}/stream` | proxy with `Range` |
| GET | `/api/v1/orgs/{slug}/jobs/{id}/events` | progress SSE |
| PATCH | `/api/v1/orgs/{slug}/events/{id}` | review |
| GET/POST/PUT/DELETE | `/api/v1/orgs/{slug}/profiles` | camera profiles |
| GET/POST | `/api/v1/orgs/{slug}/members` | members and invitations |
| GET/POST/PUT | `/api/v1/orgs/{slug}/groups` | groups and permissions |
| GET/POST/DELETE | `/api/v1/orgs/{slug}/api-keys` | API keys |
| GET | `/api/v1/orgs/{slug}/audit` | audit log |
| POST | `/api/v1/ingest/uploads` | upload via API key |
| POST | `/api/v1/ingest/batches` | ingestion batch |

## Errors

| Status | Meaning |
|---|---|
| `400` | invalid payload |
| `401` | no session or invalid credential |
| `403` | missing permission |
| `404` | resource does not exist **or belongs to another organization** |
| `409` | state conflict (e.g. duplicate name) |
| `413` | upload above the limit |
| `429` | login rate limit |

Errors follow the standard FastAPI format (`detail`), with messages in Portuguese
when the source is the application.

## Machine ingestion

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

SHA-256 deduplication still applies: re-uploading the same file returns the
existing video and job.

## Versioning

- Routes under `/api/v1`.
- Incompatible changes require a new major.
- Environment variable changes are recorded in the
  [changelog](/project/changelog/).

## Next steps

- [Webhooks](/reference/webhooks/)
- [Architecture](/reference/architecture/)
