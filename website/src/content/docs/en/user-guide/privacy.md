---
title: Privacy and DSR
description: Configure retention, legal hold, and data subject requests.
---

OpenOju treats privacy as an operation, not an FAQ: retention is configurable,
legal hold suspends disposal, and each organization has a public form for data
subject requests (DSR).

## Retention

| Data | Default | Variable |
|---|---:|---|
| Media (originals, proxies, clips, thumbnails) | 30 days | `OJU_RETENTION_MEDIA_DAYS` |
| Event metadata | 12 months | organization policy |
| Access logs | 6 months | `OJU_RETENTION_ACCESS_LOG_MONTHS` |
| Audit logs | 12 months | `OJU_RETENTION_AUDIT_MONTHS` |
| Sessions | 30 days | `OJU_RETENTION_SESSION_DAYS` |
| Webhook deliveries | 30 days | `OJU_RETENTION_WEBHOOK_DAYS` |
| Invitations | 7 days | fixed |
| Incomplete uploads | 48 hours | fixed |

The maintenance job runs every `OJU_MAINTENANCE_INTERVAL_S` (1 hour) and records
the number of records removed per type. Failures raise an operational alert.

:::caution
The Marco Civil requires access logs to be retained for at least 6 months. Do not
configure lower values for `OJU_RETENTION_ACCESS_LOG_MONTHS`.
:::

## Legal hold

Legal hold suspends the disposal of a video and its associated events, regardless
of the retention policy. Use it for:

- internal investigation;
- court order;
- audit or forensic examination;
- security incident.

The hold is recorded in the audit log with author, date, and justification. Manual
deletion is also blocked while the hold is active.

## DSR — data subject requests

Each organization has a public page:

```text
https://openoju.example.com/privacy/{slug}
```

It presents the current privacy policy and the request form. The recommended
flow:

1. The data subject describes the request and provides a contact.
2. The organization verifies identity through an independent channel.
3. The team with `data_subject_requests.manage` locates the data.
4. The response is recorded and sent within 15 days.
5. Export and deletion actions are recorded in the audit log.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Public privacy page and DSR form](/screens/privacy-public.png)

*Public page per organization, with the policy and request form.*

## Export and deletion

- Exports must exclude third-party data that is not the subject of the request.
- Deletion removes media and metadata, unless there is a legal obligation or a
  legal hold.
- Data from another organization never appears in the result: cross-tenant
  isolation returns 404.
- Disposal is recorded without personal content.

## Organization settings

The privacy screen lets you edit:

- policy and camera notice texts;
- data protection officer (DPO) contact;
- allowed retention periods;
- published version of the policy.

Changes require `privacy.manage` and are audited.

## Reference documents

- [LGPD checklist](/security/lgpd-checklist/)
- [ROPA](/security/ropa/)
- [RIPD](/security/ripd/)
- [Retention policy](/security/retention/)
- [Incident response](/security/incident-response/)

## Next steps

- [Administration](/user-guide/administration/)
- [Privacy templates](/security/templates/)
