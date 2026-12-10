---
title: Kubernetes and Helm
description: Install the hardened chart, choose a preset, and understand migrations.
---

The chart lives in `deploy/helm/openoju` and covers the API, worker, dispatcher,
maintenance, migrations, ingress, PDB, NetworkPolicy, and ServiceAccount with
IRSA/Workload Identity.

## Quick install

```bash
helm upgrade --install openoju deploy/helm/openoju \
  --namespace openoju --create-namespace \
  -f deploy/helm/openoju/values-minimal.yaml
```

The `minimal` preset deploys embedded Postgres and MinIO and generates the Secret
with `secrets.create=true`. Good for evaluation on a single node.

## Presets

| File | Target | Database | Object storage | VAAPI |
|---|---|---|---|---|
| `values-minimal.yaml` | lab | embedded | embedded | no |
| `values-onprem.yaml` | k3s/RKE2/Talos | embedded | embedded | yes |
| `values-aws.yaml` | EKS | RDS | S3 + IRSA | no |
| `values-gcp.yaml` | GKE | Cloud SQL | GCS (interop) | no |
| `values-azure.yaml` | AKS | Flexible Server | MinIO in cluster | no |
| `values-magalu.yaml` | MKE (experimental) | DBaaS | Object Storage | no |

The cloud presets expect Terraform to have already created the database, bucket,
and role. Use the [wizard](/provisioning/wizard/) to generate `values.yaml` from
the outputs.

## Secret

In production, the Secret is created outside the chart:

```bash
kubectl -n openoju create secret generic openoju-secrets \
  --from-literal=OJU_DATABASE_URL='postgresql+psycopg://...' \
  --from-literal=OJU_SECRET_KEY='...' \
  --from-literal=OJU_FERNET_KEY='...' \
  --from-literal=OJU_SETUP_TOKEN='...' \
  --from-literal=OJU_S3_ACCESS_KEY='...' \
  --from-literal=OJU_S3_SECRET_KEY='...' \
  --from-literal=OJU_OIDC_CLIENT_SECRET='...'
```

`secrets.create=true` generates the keys with `randAlphaNum` and preserves
existing ones via `lookup`. Use it only in development: a `helm uninstall`
without `--keep-history` deletes the Secret.

## Migrations

`alembic upgrade head` runs in a hook Job. The API does **not** migrate on start,
so `replicaCount.api` can be greater than 1 without migration races.

The hook is `pre-install,pre-upgrade` when the Secret already exists and the
database is external. It becomes `post-install,pre-upgrade` when:

- `secrets.create=true` (dev/minimal) — the Secret only exists with the release;
- or `postgresql.enabled=true` — the Postgres Service only exists after the
  StatefulSet.

In those cases the API starts before the migrations and may restart for a few
seconds until the Job finishes.

To disable it:

```bash
--set migrations.enabled=false
```

## Storage and volumes

| Volume | Mode | When to use |
|---|---|---|
| `media.mode=pvc` | PVC | `local` backend; requires a shared volume (RWX) |
| `media.mode=emptyDir` | ephemeral | S3/GCS/Azure backend; per-pod scratch |
| `data.mode=emptyDir` | ephemeral | recommended with S3, since job logs go to the bucket |

`emptyDir.sizeLimit` must fit the largest video imported through multipart
upload (`OJU_UPLOAD_MAX_BYTES`).

## High availability

| Item | Requirement |
|---|---|
| `replicaCount.api > 1` | `OJU_RATE_LIMIT_BACKEND=postgres` |
| `replicaCount.worker > 1` | none (the queue uses `SKIP LOCKED`) |
| `pdb.enabled=true` | the component's `replicaCount` > 1 |
| RWX | only if `media.mode=pvc` |

## VAAPI

`vaapi.enabled=true` mounts `/dev/dri` via `hostPath` and adds
`supplementalGroups`. In the cloud, keep it `false`: the worker falls back to CPU
and avoids pods stuck in `Pending`.

## Verification

```bash
helm test openoju -n openoju
```

The test queries `/api/health` from inside the cluster and accepts `ok` or
`degraded`.

## Install hook failure

If the first `install` fails in a hook, the release stays `failed`. A subsequent
`helm upgrade --install` runs **pre-upgrade** hooks before the resources — with
embedded Postgres this repeats the error. Before trying again:

```bash
helm uninstall <release> -n <ns>
kubectl -n <ns> delete job <release>-openoju-migrate --ignore-not-found
```

## Provider notes

- **AWS**: annotate the ServiceAccount with the IRSA role; the ALB needs a high
  `idle_timeout` for long downloads.
- **GCP**: GCS in interoperability mode requires HMAC keys and
  `addressing_style: path`; use `OJU_S3_REGION=auto`.
- **Azure**: Blob is not S3; the preset uses the native `azure` backend with
  Workload Identity.
- **Magalu**: there is no RWX; keep `media.mode=emptyDir` and
  `OJU_STORAGE_BACKEND=s3`.

## Next steps

- [Production deployment](/operations/deployment/)
- [Backup](/operations/backup/)
- [Upgrade](/operations/upgrade/)
