---
title: Upgrade
description: Update the application, run migrations, and validate without losing data.
---

## Before you start

1. Read the `CHANGELOG.md` for the target version.
2. Back up Postgres and the object storage.
3. Check for destructive migrations or variable changes.

## Docker Compose

```bash
docker compose pull
docker compose run --rm api alembic upgrade head
docker compose up -d
```

## Kubernetes

The chart already runs `alembic upgrade head` in a hook Job. Update the image and
the values:

```bash
helm upgrade openoju deploy/helm/openoju \
  --namespace openoju \
  -f deploy/helm/openoju/values.yaml \
  --set image.tag=vX.Y.Z
```

Follow the rollout:

```bash
kubectl -n openoju rollout status deploy/openoju-openoju
kubectl -n openoju logs job/openoju-openoju-migrate
```

## Post-upgrade validation

```bash
curl -fsS https://openoju.example.com/api/health
```

- log in;
- upload a small video and wait for the analysis;
- confirm that webhooks and retention keep working;
- monitor errors for 24h.

## Rollback

- Revert the image tag.
- Destructive migrations require restoring the backup; this project's migrations
  are additive by default.
- Never reuse an `OJU_SETUP_TOKEN` that has already been consumed.
- If the migrations hook fails, delete the Job before trying again:

```bash
kubectl -n openoju delete job openoju-openoju-migrate --ignore-not-found
```

## Compatibility

- The API is versioned at `/api/v1` and stays compatible within the same major.
- Environment variable changes are recorded in the changelog.
- The `OJU_` prefix replaced `CAMERA_` in a breaking change that is already
  complete.

## Next steps

- [Backup](/operations/backup/)
- [Validation](/operations/validation/)
