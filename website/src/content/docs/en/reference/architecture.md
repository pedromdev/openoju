---
title: Architecture
description: Components, job queue, outbox, and trust boundaries.
---

## Components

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

| Component | Responsibility |
|---|---|
| API | authentication, CRUD, upload, SSE, playback, static files |
| Worker | analysis, proxy, thumbnails, clips, job logs |
| Dispatcher | outbox fan-out and webhook delivery |
| Maintenance | retention of media, metadata, logs, and sessions |
| Postgres | catalog, queue (`SKIP LOCKED`), outbox, auditing |
| Object storage | media, artifacts, and job logs |

## Analysis flow

1. The API validates and stores the video; computes SHA-256 and deduplicates per
   organization.
2. A job is inserted into the Postgres queue.
3. The worker claims the job with `SELECT ... FOR UPDATE SKIP LOCKED`.
4. It downloads the video (or uses the local file), generates the MP4 proxy, and
   samples frames.
5. It applies masks, MOG2, frame differencing, and the brightness filter.
6. It aggregates events, writes thumbnails/clips, and updates the video.
7. It emits `event.created` and `analysis.completed` to the outbox, in the same
   transaction.
8. The dispatcher delivers webhooks with HMAC and backoff.
9. The API serves the result; the frontend receives progress via SSE.

## Why the outbox

Writing the domain event and the outbox record in the same transaction guarantees
**at-least-once** delivery without losing events when the dispatcher goes down.
Consumers must deduplicate by `id`/`X-Camera-Delivery`.

## Why `SKIP LOCKED`

It allows multiple workers without an external broker and without duplicate jobs.
The queue lives in Postgres alongside the catalog — one fewer component to
operate.

## Storage

- `local`: the API and worker need a shared volume.
- `s3`: uploads directly to the bucket, presign, and job logs in object storage.
- `azure`: staged blocks and SAS; Workload Identity on AKS.

Without RWX, use `media.mode=emptyDir` and remote storage. The job log is published
to the bucket so any replica can read it.

## Trust boundaries

| Boundary | Control |
|---|---|
| Internet → API | TLS, rate limiting, session/CSRF or API key |
| API → Postgres | dedicated role, queries scoped by org |
| API/worker → storage | short-lived credentials or workload role |
| Organization A → B | slug scoping, cross-tenant 404, tests |
| Webhook → destination | HMAC, SSRF guard, HTTPS |
| Operator → data | local groups, audit/access logs |

## Decisions

- Migrations in a hook Job, not on API start.
- SQLite only in tests; production uses Postgres.
- IdP claims do not grant permission.
- Webhook events keep `X-Camera-*` headers for compatibility.

## Next steps

- [HTTP API](/reference/api/)
- [Security](/security/overview/)
