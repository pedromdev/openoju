---
title: Overview
description: What OpenOju is, what is implemented, and how the pieces fit together.
---

**OpenOju** is a self-hosted, open-source platform for ingesting videos from
security cameras, detecting motion asynchronously, and reviewing the resulting
events in a UI. The application is multi-organization and was designed to
operate on sensitive data: opaque sessions, per-organization isolation, audit
logs, configurable retention, and LGPD/Marco Civil workflows.

> **About the name** — *Ojú* is a Yoruba word for "eyes" or "face". The name is
> a cultural reference to the idea of attentive observation, not a reference to
> orishas or religious practices.

## What you get

### Catalog and analysis

- Multipart upload through the UI and multipart chunked upload for large files.
- Import by path/folder inside the media directory, with deduplication by
  SHA-256 **per organization**.
- MP4 proxy generation for browser playback.
- Motion analysis with OpenCV: MOG2 + frame differencing, masks per camera
  profile, global brightness change suppression, and temporal aggregation with
  hysteresis.
- Postgres job queue, dedicated worker, and real-time progress (SSE).
- Events with a midpoint thumbnail, short clip, score, and review
  (confirm/discard).
- Transactional outbox for `event.created`, `analysis.completed`, and
  `analysis.failed`, with a signed webhook dispatcher.

### Identity, tenancy, and security

- Postgres with dedicated database and role.
- Opaque session with `HttpOnly`, `Secure`, and `SameSite=Lax` cookie; CSRF
  double-submit.
- Argon2id password hashing.
- Initial setup protected by `OJU_SETUP_TOKEN`, with organization, owner, default
  groups, and the `Default` profile.
- Local permission groups: `Owner`, `Admin`, `Operator`, `Viewer`, and custom
  groups. IdP claims do **not** grant permission.
- API keys `oju_<prefix>_<secret>` with HMAC-SHA256 hash, scopes, expiration, and
  revocation.
- All catalog routes are scoped by `/api/v1/orgs/{slug}`, and resources from
  another organization return 404.
- Audit logs for administrative actions and access logs for viewing, streaming,
  downloading, and deletion.

### Operations

- MinIO/S3 with presigned multipart and playback via signed URL; native backend
  for Azure Blob.
- Webhook dispatcher with HMAC, retry/backoff, and SSRF protection.
- Maintenance with retention for media, metadata, logs, and sessions.
- Legal hold and DSR with a public form per organization.
- Hardened Helm chart, Terraform stacks for AWS/GCP/Azure/Magalu, and a
  provisioning wizard.
- Apache-2.0 license and compliance templates under
  [Security and LGPD](/security/overview/).

## How it works

```text
navegador / API key
        │
        ▼
   API (FastAPI) ──► Postgres (catálogo, fila, outbox)
        │                    │
        │                    ▼
        │              worker (OpenCV)
        │                    │
        ▼                    ▼
  object storage ◄──── proxy, thumbnails, clipes
        │
        ▼
  UI Angular (vídeos, eventos, revisão, admin)
```

1. A video enters through upload or import and is written to storage.
2. A job is queued in Postgres.
3. The worker downloads the video, generates the proxy, and runs the analysis.
4. Events, thumbnails, and clips are persisted; progress is streamed via SSE.
5. The UI lets you review, confirm, or discard events; the dispatcher delivers
   webhooks.

## Requirements

| Scenario | Requirements |
|---|---|
| Local evaluation | Docker and Docker Compose; Python 3.12 for the scripts |
| Development | Python 3.12+, Node.js 24+, FFmpeg |
| Production | Kubernetes, Postgres 16, S3-compatible object storage or Azure Blob |

There is no GPU dependency: VAAPI is optional and falls back to CPU.

## Known limitations

- There is no facial recognition, biometrics, or audio capture by default.
- SQLite exists only in the test suite; production uses Postgres.
- The root `docker-compose.yml` is a development environment: production runs on
  Kubernetes.
- Media encryption at rest (LUKS/SSE) is the deployer's responsibility and is
  recorded as an open item in the
  [RIPD](/security/ripd/).

## Next steps

- [Quickstart with Docker](/getting-started/quickstart/)
- [Initial setup](/getting-started/initial-setup/)
- [Architecture](/reference/architecture/)
- [Provisioning on Kubernetes](/provisioning/overview/)
