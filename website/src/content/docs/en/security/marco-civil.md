---
title: Marco Civil
description: Access and audit log retention requirements.
---

Reference: Law 12.965/2014, arts. 10, 13, 15, and 22 to 24.

## Scope

The application records resource access logs and administrative actions for
security, auditing, and compliance with legal obligations. This document covers the
self-hosted deployer.

## Access logs (6 months)

Record at minimum:

- date and time (UTC);
- organization;
- user or API key;
- action (`view_video`, `stream`, `download_clip`, `export`, `delete`, ...);
- resource type and identifier;
- source IP address;
- user agent;
- result (success/denied).

Rules:

- minimum retention of 6 months;
- storage in a controlled environment with restricted access;
- use for a different purpose without a legal basis is prohibited;
- logs must not contain video content or unnecessary sensitive data;
- automatic disposal after the period, unless there is a legal obligation or a
  legal hold.

## Audit logs (12 months)

Administrative actions (members, groups, API keys, webhooks, privacy, settings)
generate an immutable audit trail for 12 months, with actor, resource, metadata,
and IP.

## Transparency

- The privacy policy must describe the logs collected.
- Data subject requests about logs must be handled within the limits of the law.
- A court order for disclosure must go through legal review.

## Log security

- Least-privilege access.
- Protected backup.
- Synchronized clock (NTP).
- Monitoring of write failures.

## Configuration

```bash
OJU_RETENTION_ACCESS_LOG_MONTHS=6
OJU_RETENTION_AUDIT_MONTHS=12
```

:::caution
Do not configure values below the legal minimums. Maintenance records the number
of records removed per type; failures raise an operational alert.
:::

## Known open items

- Configurable retention per organization.
- Signed log export for external auditing.

## Next steps

- [Retention and disposal](/security/retention/)
- [Incident response](/security/incident-response/)
