---
title: Local Compose
description: Self-contained environment with named volumes, no host bind mounts.
---

`compose.local.yml` runs the full OpenOju stack without mounting host directories.
Postgres, MinIO, data, and media live in named Docker volumes.

## Start it up

```bash
make local-up
```

`scripts/local-env.sh` creates `.env.local` with `600` permissions, generates the
keys, and serves the API at `http://localhost:8000`.

If the port is busy:

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## Components

| Component | Persistence |
|---|---|
| Postgres | `openoju-local_postgres` volume |
| MinIO | `openoju-local_minio` volume |
| Job data/logs | `openoju-local_data` volume |
| Media/scratch | `openoju-local_media` volume |

No bind mounts of `/srv`, `/mnt`, home, or `./data` are created. Import by path
and the folder watcher are disabled; uploads go through the UI/API to MinIO.

## Operations

```bash
make local-logs
make local-down      # preserva volumes
make local-reset     # remove volumes e todos os dados
```

## When to use it

| Scenario | Compose |
|---|---|
| Evaluate without touching the host | `compose.local.yml` / `make local-up` |
| Development with bind mounts | the root `docker-compose.yml` |
| Production | Kubernetes |

## Documentation screenshots

The screenshot demo uses the same compose file with an isolated project:

```bash
./scripts/screenshots/demo_up.sh
./scripts/screenshots/demo_down.sh
```

It uses its own ports (8099/9099), the `openoju:demo` image, and
`openoju-demo_*` volumes, without touching your local or production environment.
Media is always synthetic.

## Next steps

- [Quickstart](/getting-started/quickstart/)
- [Production deployment](/operations/deployment/)
