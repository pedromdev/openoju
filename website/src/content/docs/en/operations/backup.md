---
title: Backup
description: Protect Postgres, object storage, and secrets with tested restores.
---

Backing up OpenOju has three parts: database, media, and configuration. All three
must be in the same recovery plan.

## Postgres

Use a libpq URL (without the SQLAlchemy `+psycopg` suffix):

```bash
pg_dump "$PG_DATABASE_URL" -Fc -f backup-openoju-$(date +%F).dump
```

Restore into an empty database:

```bash
pg_restore -d "$PG_DATABASE_URL" --clean --if-exists \
  backup-openoju-YYYY-MM-DD.dump
```

If Postgres runs in a container:

```bash
docker exec -i <container> pg_dump ... > backup.dump
docker exec -i <container> pg_restore ... < backup.dump
```

## MinIO / S3

```bash
mc alias set openoju https://s3-openoju.example.com \
  "$OJU_S3_ACCESS_KEY" "$OJU_S3_SECRET_KEY"
mc mirror --preserve openoju/openoju ./backup-minio
```

Restore:

```bash
mc mirror --preserve ./backup-minio openoju/openoju
```

With Azure Blob, use `az storage blob download-batch` or the equivalent storage
mirror.

## Configuration

- Keep `.env` (mode 600) or the Kubernetes Secret in a separate vault.
- Changing `OJU_SECRET_KEY` invalidates sessions and API keys.
- `OJU_FERNET_KEY` is required to decrypt webhook and IdP secrets.
- The wizard's `answers.yaml`, `values.yaml`, and `outputs.json` should be
  versioned in the environment's vault.

:::caution
Without `OJU_FERNET_KEY`, webhook and OIDC secrets cannot be recovered.
Without `OJU_SECRET_KEY`, all existing sessions and API keys stop working.
:::

## Suggested RPO/RTO

| Item | Frequency | RPO |
|---|---|---|
| Postgres | daily | 24h |
| MinIO/S3 | daily | 24h |
| Configuration | on every change | immediate |

Test the restore quarterly in an isolated environment. A backup that has never
been tested is not a backup.

## Restore order

1. Restore the Secret/configuration.
2. Restore Postgres.
3. Restore the object storage.
4. Start the API, worker, dispatcher, and maintenance.
5. Validate `/api/health`, login, and a video with events.

## Next steps

- [Upgrade](/operations/upgrade/)
- [Validation](/operations/validation/)
