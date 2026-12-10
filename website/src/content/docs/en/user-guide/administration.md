---
title: Administration
description: Manage members, groups, API keys, SSO, and audit logs.
---

The **Administration** area centralizes the organization's identity, access, and
audit trails.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Administration with members and groups](/screens/administration.png)

*Administration: members, groups, and organization permissions.*

## Members and invitations

Members join through an invitation or OIDC provisioning. Permissions:

| Action | Permission |
|---|---|
| view members | `members.view` |
| invite | `members.invite` |
| edit/remove | `members.manage` |

Invitations expire in 7 days and are recorded in the audit log. The last owner
cannot be removed.

## Groups and permissions

Groups are local to the organization. IdP claims do not grant permission: the link
between user and group is explicit.

| Group | Permissions |
|---|---|
| `Owner` | all, including removing administrators |
| `Admin` | all, except removing the last owner |
| `Operator` | upload, analysis, review, deletion, and profiles |
| `Viewer` | read access to videos, events, profiles, and jobs |

Available permissions:

```text
organization.view      organization.manage
members.view           members.invite          members.manage
groups.manage
videos.view            videos.upload           videos.manage
videos.analyze         events.view             events.review
profiles.view          profiles.manage         jobs.view
jobs.cancel            api_keys.manage         webhooks.manage
audit.view             privacy.manage          data_subject_requests.manage
```

Custom groups allow, for example, a `Reviewer` with `events.review` but without
`videos.manage`, or an `Auditor` with only `audit.view`.

## API keys

API keys authenticate machines and ingestion pipelines:

```text
oju_<prefix>_<secret>
```

- the secret is stored as an HMAC-SHA256 hash, never in plaintext;
- the organization is implicit in the credential;
- available scopes: `ingest:write`, `videos:read`, `events:read`,
  `profiles:read`;
- expiration and revocation are mandatory in operations;
- `organization_id` in the request body is ignored.

![API keys tab with the ingest:write scope](/screens/administration-api-keys.png)

*API keys tab: name, scopes, and revocation.*

Ingestion example:

```bash
curl -X POST https://openoju.example.com/api/v1/ingest/uploads \
  -H "Authorization: Bearer $OJU_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"filename":"portaria.mp4","size":12345678}'
```

Rotate keys periodically and immediately revoke any exposed credential.

## SSO OIDC

```bash
OJU_OIDC_ENABLED=true
OJU_OIDC_ISSUER=https://idp.example.com/realms/openoju
OJU_OIDC_CLIENT_ID=openoju
OJU_OIDC_CLIENT_SECRET=...
OJU_OIDC_REDIRECT_URI=https://openoju.example.com/api/v1/auth/oidc/callback
OJU_OIDC_SCOPES="openid email profile"
OJU_OIDC_AUTO_PROVISION=false
OJU_OIDC_DEFAULT_GROUP=Viewer
```

With `AUTO_PROVISION=true`, the first login creates the user in the default group.
Without it, the user must be invited first. The owner's local login remains
available as break-glass.

:::caution
Do not map IdP roles directly to permissions. OpenOju ignores authorization claims
on purpose: the source of truth is the local group.
:::

## Logs

| Log | Content | Default retention |
|---|---|---|
| Audit log | administrative actions, with actor, resource, IP, and metadata | 12 months |
| Access log | viewing, streaming, download, export, and deletion | 6 months |

The audit log is required for investigations and data subject requests. The access
log meets the log retention requirements of the Marco Civil. See
[Marco Civil](/security/marco-civil/).

## Webhooks

Webhook endpoints are managed per organization and require `webhooks.manage`.
Each endpoint has its own secret (encrypted with `OJU_FERNET_KEY`), event list, and
delivery history. The contract is in [Webhooks](/reference/webhooks/).

## Next steps

- [Privacy and DSR](/user-guide/privacy/)
- [Security](/security/overview/)
- [Environment variables](/reference/environment/)
