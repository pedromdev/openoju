---
title: Initial setup
description: Create the organization, the owner, and the default groups using the one-time token.
---

Initial setup is the only moment when the application accepts the creation of an
organization without a session. It is protected by `OJU_SETUP_TOKEN`, a
single-use token defined in the environment.

## Before you start

- `OJU_SETUP_TOKEN` defined (at least 32 random characters in production).
- `OJU_PUBLIC_BASE_URL` pointing to the real public URL.
- TLS configured: the session cookie uses `Secure` by default
  (`OJU_COOKIE_SECURE=true`).

:::caution
Never reuse a setup token that has already been consumed. If you need to recreate
the installation, generate another token and restart the API.
:::

## Through the UI

Open `/setup` and provide:

| Field | Note |
|---|---|
| Token | Value of `OJU_SETUP_TOKEN` |
| Organization | Display name, e.g. `Acme Security` |
| Slug | URL identifier, e.g. `acme` |
| Owner | Email, password, and name of the first administrator |

When you finish, the owner's session is created automatically.

## Through the API

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/setup \
  -H 'Content-Type: application/json' \
  -d '{
    "token": "'"$OJU_SETUP_TOKEN"'",
    "organization_name": "Acme Security",
    "organization_slug": "acme",
    "owner_email": "owner@acme.example",
    "owner_password": "uma-senha-longa-e-unica",
    "owner_display_name": "Owner Acme"
  }'
```

Response `201` with the organization and user created.

## What is created

- organization and logical database;
- owner user with an Argon2id password;
- system groups: `Owner`, `Admin`, `Operator`, `Viewer`;
- `Default` camera profile;
- default privacy and retention settings.

## Groups and permissions

Permissions are granted through local groups. IdP claims do not grant access.

| Group | Summary |
|---|---|
| `Owner` | Full control; cannot be removed. |
| `Admin` | Full administration, except removing the last owner. |
| `Operator` | Upload, analysis, review, deletion, and profiles. |
| `Viewer` | Read-only. |

Custom groups can combine granular permissions such as
`videos.manage`, `events.review`, `api_keys.manage`, and `audit.view`. See the
full list in [Administration](/user-guide/administration/).

## First tasks

1. Create a [camera profile](/user-guide/camera-profiles/) with the masks for
   your scene.
2. Invite members and assign groups.
3. Create an [API key](/user-guide/administration/#api-keys) for machine
   ingestion.
4. Review the [privacy settings](/user-guide/privacy/) and retention.
5. If you plan to use SSO, configure [OIDC](/user-guide/administration/#sso-oidc).

## Break-glass

If the IdP becomes unavailable, the owner's local login keeps working. The
owner can create another local user with the `Owner` group and use that access
to recover operations. Revoke the temporary access afterward.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `setup_required: false` | Setup already completed; use normal login. |
| `401 invalid setup token` | Incorrect token or already consumed. |
| `400 slug inválido` | Use lowercase letters, digits, and hyphens. |
| Redirects to `/login` | Organization already exists. |
