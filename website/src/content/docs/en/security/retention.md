---
title: Retention and disposal
description: Default periods, legal hold, and automatic purge.
---

## Retention table

| Data | Default period | Configurable | Notes |
|---|---:|---|---|
| Video originals | 30 days | Yes, per organization | basis for reprocessing |
| MP4 proxies | 30 days | Yes | derived from the original |
| Event clips | 30 days | Yes | derived from the original |
| Thumbnails | 30 days | Yes | derived from the original |
| Event metadata | 12 months | Yes | review and history |
| Access logs | 6 months | Not below 6 months | Marco Civil |
| Audit logs | 12 months | Not below 12 months | administrative actions |
| Sessions | 30 days | Yes | early revocation allowed |
| Invitations | 7 days | Yes | expire automatically |
| Webhook deliveries | 30 days | Yes | diagnostics |
| Incomplete upload sessions | 48 hours | Yes | automatic cleanup |

## Variables

```bash
OJU_RETENTION_MEDIA_DAYS=30
OJU_RETENTION_ACCESS_LOG_MONTHS=6
OJU_RETENTION_AUDIT_MONTHS=12
OJU_RETENTION_SESSION_DAYS=30
OJU_RETENTION_WEBHOOK_DAYS=30
OJU_MAINTENANCE_INTERVAL_S=3600
```

## Rules

1. Legal hold overrides any period and suspends disposal.
2. A specific legal obligation may require longer retention, with a record.
3. The purge runs in maintenance and records counts per type.
4. Purge failures raise an operational alert.
5. Disposed data cannot be recovered from backups within the rotation period set
   by the deployer.
6. Disposal logs are kept without personal content.

## Implementation

- Dedicated retention job (`app.maintenance`).
- Queries always filtered by organization.
- Metrics: items removed, bytes freed, errors.

## Open items

- Define backup retention per deployer.
- Implement SSE/LUKS for media at rest.

## Next steps

- [Privacy and DSR](/user-guide/privacy/)
- [Marco Civil](/security/marco-civil/)
