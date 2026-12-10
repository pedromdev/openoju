---
title: Security overview
description: Session, tenancy, API key, audit, and header controls.
---

OpenOju was designed to operate on sensitive data. This page summarizes the
implemented controls; operational details are in
[Administration](/user-guide/administration/).

## Authentication

| Mechanism | Detail |
|---|---|
| Session | opaque `HttpOnly`, `Secure`, `SameSite=Lax` cookie |
| CSRF | double-submit (`openoju_csrf` + `X-CSRF-Token` header) |
| Password | Argon2id |
| SSO | OIDC with state and PKCE when supported |
| API key | `oju_<prefix>_<secret>`, HMAC-SHA256 hash, scopes, and expiration |
| Break-glass | the owner's local login remains available |

## Tenancy

- All catalog routes are scoped by `/api/v1/orgs/{slug}`.
- Resources from another organization return **404**, not 403, to avoid revealing
  existence.
- The organization of an API key is implicit in the credential; `organization_id`
  in the body is ignored.
- Cross-tenant isolation tests are part of the suite.

## Authorization

- Permissions are granted through local groups.
- IdP claims do not grant permission.
- A permission is denied unless it is explicitly present.
- System groups: `Owner`, `Admin`, `Operator`, `Viewer`; custom groups combine
  granular permissions.

## Auditing

| Log | Content | Retention |
|---|---|---|
| Audit log | administrative actions, actor, resource, IP, metadata | 12 months |
| Access log | view, stream, download, export, delete | 6 months |

Logs store neither video content nor unnecessary sensitive data.

## Network and application protections

- Security headers (HSTS, `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`).
- Login rate limiting (`OJU_LOGIN_RATE_LIMIT_*`), with a Postgres backend for
  multiple replicas.
- Webhooks with HMAC, retry/backoff, and SSRF protection (blocking private IPs,
  loopback, and metadata endpoints).
- Webhook and IdP secrets encrypted at rest with `OJU_FERNET_KEY`.
- Uploads validated by size and type; import paths restricted to the media root.

## Deployer responsibilities

- TLS and DNS.
- Encryption at rest (LUKS/SSE) — recorded as an open item in the RIPD.
- Backup and restore testing.
- Rotation of `OJU_SECRET_KEY`, `OJU_FERNET_KEY`, API keys, and cloud
  credentials.
- Periodic review of groups and access.

## References

- [LGPD checklist](/security/lgpd-checklist/)
- [Marco Civil](/security/marco-civil/)
- [Retention](/security/retention/)
- [Incident response](/security/incident-response/)

## Next steps

- [Administration](/user-guide/administration/)
- [Environment reference](/reference/environment/)
