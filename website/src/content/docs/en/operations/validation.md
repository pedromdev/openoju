---
title: Validation
description: Prove that the API, storage, analysis, and edge work end to end.
---

## Health

```bash
curl -fsS https://openoju.example.com/api/health
```

The response includes `status` (`ok` or `degraded`) and disk space. `degraded`
indicates the media volume is unavailable; the API keeps responding and does not
enter a restart loop.

## Doctor and plan

```bash
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
```

`doctor` checks binaries, credentials, kubeconfig, and plugins. `plan` writes
`render.yaml` with the Helm manifest and the Terraform plan.

## E2E

`scripts/e2e.py` covers the first-use path against any instance:

```bash
python3 scripts/make_sample.sh /tmp/moving.mp4
python3 scripts/e2e.py --token "$OJU_SETUP_TOKEN" \
  --video /tmp/moving.mp4 --log-reads 6
```

| Step | What it validates |
|---|---|
| health / setup / login | API, token, session, and CSRF |
| simple upload | multipart `POST /videos/upload` |
| chunked upload | `init` → `PUT parts` → `complete` |
| presigned upload | API key → signed URLs → `complete` |
| analysis | worker downloads from storage, runs OpenCV, and completes the job |
| job log | `GET /jobs/{id}/log` with 2 replicas |
| media | stream, thumbnail, events, thumbnail, and clip |
| rate limit | 429 after N login attempts (optional) |

:::note
Use only synthetic media. `make_sample.sh` generates a dark scene with a moving
square; never commit real footage or customer data.
:::

## CI matrix

CI runs the E2E on a `kind` cluster with two API replicas, Postgres, and MinIO:

- migrations in a hook Job;
- job log served from object storage;
- shared rate limiting with `OJU_RATE_LIMIT_BACKEND=postgres`;
- multipart upload with a 5 MiB minimum part.

## CPU vs VAAPI benchmark

Reference clip 1280×720, H.264, 5 minutes:

| Pipeline | CPU | VAAPI | Gain |
|---|---:|---:|---:|
| Decode + 1 fps + 640×360 + pipe | 29.13 s | 11.79 s | 2.47× |
| Full analyzer | 39.58 s | 16.69 s | 2.37× |
| Detected events | 2 | 2 | identical |

The `auto` decoder prefers VAAPI for H.264/H.265 when the device exists and falls
back to CPU automatically. The H.264 proxy is still remuxed (`-c:v copy`), with no
encoding.

## Brightness filter

Global brightness changes (IR → color at dawn, lights turning on) are detected by
mean and difference ratio. The frame is discarded and the background is reset,
avoiding a multi-minute false event.

## Midpoint thumbnail

Thumbnails use the event's midpoint and `?v=mid` in the URL, with
`Cache-Control: no-cache`. The `scripts/backfill_thumbnails.py` script regenerates
existing thumbnails without reanalyzing the video.

## Acceptance checklist

- [ ] `/api/health` ok
- [ ] login and CSRF work
- [ ] simple, chunked, and presigned upload
- [ ] job completes and the log is readable
- [ ] stream returns `206` for `Range`
- [ ] events have a thumbnail and a clip
- [ ] signed URL opens in the browser
- [ ] webhooks delivered with a valid signature
- [ ] retention runs and records counts

## Next steps

- [Per-cloud verification](/provisioning/verification/)
- [Backup](/operations/backup/)
