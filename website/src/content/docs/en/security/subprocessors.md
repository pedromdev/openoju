---
title: Subprocessors
description: Public list of third parties that may process data.
---

> Public list of subprocessors per deployer. Update it when engaging or removing
> services.

| Subprocessor | Purpose | Data processed | Location | DPA | Notes |
|---|---|---|---|---|---|
| Cloudflare | CDN, TLS, and tunnel | HTTP traffic, IP | global | yes | does not store video by default |
| Hosting provider | VMs, storage, and network | all data | define | yes | includes Postgres and MinIO |
| OIDC provider | SSO authentication | email, name, subject | define | yes | IdP roles are not used |
| Email service | invitations and notifications | email, name | define | yes | optional |
| Webhook destination | event notification | event metadata | define | yes | configured per organization |

## Rules

1. No subprocessor may receive more data than necessary.
2. New subprocessors require a security assessment and an update to this list.
3. International transfers must be assessed and documented.
4. Contracts must provide for incident notification and the right to audit.

## Change history

| Date | Change |
|---|---|
| 2026-11-14 | Initial list created |

## Next steps

- [DPA](/security/dpa/)
- [LGPD checklist](/security/lgpd-checklist/)
