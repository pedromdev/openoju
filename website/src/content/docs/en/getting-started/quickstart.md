---
title: Quickstart with Docker
description: Run OpenOju locally with isolated volumes and upload your first video.
---

This path brings up the complete OpenOju stack on a single host without mounting
sensitive host directories. Postgres, MinIO, data, and media live in named
Docker volumes.

## Requirements

- Docker 24+ with Compose v2
- Python 3.12 (used by the script that generates `.env.local`)
- 4 GB of free RAM (analysis uses OpenCV)

## Start it up

```bash
make local-up
```

The `local-up` target runs `scripts/local-env.sh` and brings up
`compose.local.yml`. On the first run it:

1. generates `.env.local` with `600` permissions and random keys;
2. builds the API/worker image;
3. applies the migrations;
4. starts Postgres, MinIO, API, worker, dispatcher, and maintenance.

Services:

| Service | URL |
|---|---|
| Application | `http://localhost:8000` |
| MinIO (S3) | `http://localhost:9000` |

If port 8000 is busy:

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## Initial setup

Get the setup token:

```bash
grep OJU_SETUP_TOKEN .env.local
```

Open `http://localhost:8000`. The application redirects to `/setup` while the
installation has no organization.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Local login screen](/screens/login.png)

*Local login with email and password.*

Provide:

- setup token;
- organization name and slug;
- owner email, password, and name.

Setup creates the organization, the owner, the `Owner`, `Admin`, `Operator`, and
`Viewer` groups, and the `Default` camera profile.

## Upload your first video

Generate a synthetic clip (do not use real footage in tests):

```bash
./scripts/make_sample.sh /tmp/moving.mp4 20 640x360
```

In the UI, open **Videos** and upload the file. Analysis starts automatically and
progress appears on screen. When it finishes, the video lists the detected events.

:::tip
The default clip from `make_sample.sh` is a dark scene with a moving white
square — enough to generate events and test review without exposing real
imagery.
:::

## What to expect

- The video appears in the list with a thumbnail, duration, and event count.
- The detail view shows the player, timeline, and events.
- Each event has a midpoint thumbnail, a score, and **Confirm** and **Discard**
  actions.
- Analysis progress remains visible if you reload the page.

## Stop and clean up

```bash
make local-down    # para os containers e preserva os volumes
make local-reset   # remove containers e volumes (apaga tudo)
make local-logs    # acompanha os logs
```

## Next steps

- [Initial setup](/getting-started/initial-setup/)
- [Videos and uploads](/user-guide/videos/)
- [Events and review](/user-guide/events/)
