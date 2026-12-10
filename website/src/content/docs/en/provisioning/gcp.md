---
title: GCP
description: Provision GKE, Cloud SQL, GCS interop, and Workload Identity.
---

GKE + Cloud SQL + GCS (interoperability mode) + GCLB.

## Prerequisites

- Project with the GKE, Cloud SQL, Storage, and IAM APIs enabled.
- `gcloud auth application-default login`.
- Terraform >= 1.11, `helm`, `kubectl`.
- Static global IP and managed certificate for the Ingress.
- `gke-gcloud-auth-plugin` installed:

```bash
gcloud components install gke-gcloud-auth-plugin
```

Without the plugin, `gcloud container clusters get-credentials` works, but any
`kubectl` call fails. `provision.py doctor` checks whether it is present.

## Infrastructure

```bash
python3 scripts/provision.py init --env prod --target gcp
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

The stack creates the VPC, GKE (Autopilot or Standard with an `app` node pool),
Cloud SQL Postgres, a GCS bucket with CORS, a service account with Workload
Identity, and an HMAC key for the S3 SDK.

## Cost and sizes for validation

For a cheap validation:

```yaml
system_node_count: 1
machine_type: e2-standard-2
node_count: 1
db_instance: db-f1-micro
db_authorized_networks: ["0.0.0.0/0"]   # somente validação
```

A zonal cluster has a free control plane. Cloud SQL `db-f1-micro` is shared-core.
Since 2026, Cloud SQL creates instances in `ENTERPRISE_PLUS` by default, which
rejects shared tiers; the stack pins `edition = "ENTERPRISE"` (adjustable via
`db_edition`).

:::caution
GKE and Cloud SQL require an **open** billing account. A closed account shows
`open: false` in `gcloud billing accounts list`, and the project ends up with
`billingEnabled: false`. Reopen it and link it:

```bash
gcloud billing projects link <projeto> --billing-account=<ID>
```
:::

## Artifact Registry

```bash
gcloud artifacts repositories create openoju-val \
  --repository-format=docker --location=us-central1
gcloud auth configure-docker us-central1-docker.pkg.dev
IMG=us-central1-docker.pkg.dev/<projeto>/openoju-val/openoju:val
docker build --platform linux/amd64 -t "$IMG" .
docker push "$IMG"
```

```yaml
gcp_gar_repository: openoju-val
gcp_gar_location: us-central1
image_repository: us-central1-docker.pkg.dev/<projeto>/openoju-val/openoju
image_tag: val
```

The stack grants `roles/artifactregistry.reader` to the node service account.

## GCS as S3

```bash
OJU_STORAGE_BACKEND=s3
OJU_S3_ENDPOINT=https://storage.googleapis.com
OJU_S3_INTERNAL_ENDPOINT=https://storage.googleapis.com
OJU_S3_REGION=auto
OJU_S3_ACCESS_KEY=<hmac access id>
OJU_S3_SECRET_KEY=<hmac secret>
```

The code uses `addressing_style: path` and disables optional botocore checksums
(`x-amz-checksum-*`), which GCS rejects with `SignatureDoesNotMatch`.

Known limitation: `put_bucket_cors` may be refused depending on the bucket policy.
CORS is applied by Terraform; runtime failures are ignored.

## Workload Identity

```yaml
serviceAccount:
  annotations:
    iam.gke.io/gcp-service-account: openoju@<project>.iam.gserviceaccount.com
```

## Ingress

The preset uses `ingressClassName: gce` with a managed certificate. To use
`ingress-nginx`, change the class and use cert-manager.

## Destroy

- **Bucket**: GCS refuses removal while objects exist. Use
  `bucket_force_destroy: true` or empty it first.
- **Cloud SQL**: the provider tries to delete the database and user before the
  instance and fails if there are connections. Stop the pods and, if necessary,
  delete the instance directly:

```bash
gcloud sql instances delete <instancia> --quiet
```

## Next steps

- [Per-cloud verification](/provisioning/verification/)
- [Kubernetes and Helm](/operations/kubernetes/)
