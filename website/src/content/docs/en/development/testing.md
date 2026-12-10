---
title: Testing and CI
description: Test suite, synthetic fixtures, and GitHub Actions jobs.
---

## Backend

```bash
make test
# ou
PYTHONPATH=backend .venv/bin/python -m pytest backend/tests -q
```

The suite covers authentication, CSRF, tenancy, API keys, uploads, analysis,
thumbnails, webhooks, retention, and DSR. SQLite is used only in tests; production
uses Postgres.

Video fixtures are generated with `ffmpeg lavfi` — no real footage enters the
repository.

## Frontend

```bash
cd frontend && npm test
cd frontend && npm run build
```

Component tests and the production build run in CI.

## Scripts

```bash
pytest scripts/tests -q
```

The provisioning wizard has its own tests, including the guard that fails if a
workflow references cloud credentials.

## CI

`.github/workflows/ci.yml` runs:

| Job | What it validates |
|---|---|
| `backend` | pytest with FFmpeg installed |
| `storage-azurite` | Azure Blob integration via Azurite |
| `frontend` | Angular tests and build |
| `chart` | `helm lint`, `helm template`, kubeconform |
| `terraform` | `terraform validate` on the stacks |
| `wizard` | `provision.py` tests |
| `e2e` | `kind` cluster with 2 API replicas, Postgres, and MinIO |

The E2E uses `scripts/e2e.py`: health, setup, login, simple upload, chunked,
presigned, analysis, job log, and media. It is the test that covers multi-node
Kubernetes regressions.

## Cloud credentials

CI does **not** use real credentials. Cloud validation is local:

```bash
./scripts/cloud-setup.sh --cloud aws
./scripts/cloud-e2e.sh aws val
```

Files live in `.secrets/` (700/600, gitignored).

## Documentation

The `docs.yml` workflow runs `astro check`, `npm run build` (with internal link
validation), and publishes to GitHub Pages. Translation status is reported as a
warning, without blocking.

## Next steps

- [Contributing](/development/contributing/)
- [Validation](/operations/validation/)
