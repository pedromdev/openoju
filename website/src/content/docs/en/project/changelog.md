---
title: Changelog
description: Notable changes per version, in Keep a Changelog format.
---

The full history is in
[`CHANGELOG.md`](https://github.com/pedromdev/openoju/blob/main/CHANGELOG.md).
The project follows [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
and [Semantic Versioning](https://semver.org/lang/pt-BR/).

## Unreleased

### Added

- Trilingual documentation (pt-BR, en, zh-CN) published on GitHub Pages.
- Kubernetes provisioning: hardened chart (PDB, NetworkPolicy,
  ServiceAccount with IRSA/Workload Identity, `helm test`) and `minimal`,
  `onprem`, `aws`, `gcp`, `azure`, and `magalu` presets.
- `scripts/provision.py` wizard (`init`, `doctor`, `render`, `plan`, `apply`,
  `destroy`).
- Terraform stacks for AWS, GCP, Azure, and Magalu Cloud.
- `scripts/e2e.py` and the `e2e` CI job with a `kind` cluster.
- Optional Postgres and MinIO as chart StatefulSets.

### Changed

- Product renamed to **OpenOju**; environment prefix `CAMERA_` → `OJU_`
  (**breaking change**).
- Cookies renamed to `openoju_session`, `openoju_csrf`, and
  `openoju_oidc_state`.
- API keys moved from `cam_<prefix>_<secret>` to `oju_<prefix>_<secret>`.
- Migrations run in a hook Job, not on API start.
- Job logs go to object storage when `OJU_STORAGE_BACKEND=s3`.
- Multipart upload writes directly to the bucket with the S3 backend.
- `OJU_RATE_LIMIT_BACKEND=postgres` shares the window across replicas.
- Docker Compose documented as a local development environment.

### Fixed

- `/api/health` returns `degraded` instead of entering a restart loop when the
  media volume is unavailable.
- `boto3` does not receive empty credentials when access comes from
  IRSA/Workload Identity.
- Media paths updated to the new media root.
- `og:image` and `twitter:image` use an absolute URL.

## Versions

`v*` tags publish the image to `ghcr.io/pedromdev/openoju`. See the full file for
dates and details.

## Next steps

- [License](/project/license/)
- [Contributing](/development/contributing/)
