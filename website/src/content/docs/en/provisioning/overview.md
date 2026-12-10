---
title: Provisioning matrix
description: Supported targets, requirements, and validation status.
---

OpenOju runs on Kubernetes — local, on-premises, or in the cloud. Compose at the
repository root is for development only.

## Matrix

| Target | Cluster | Database | Object storage | Ingress | Status |
|---|---|---|---|---|---|
| Local | kind/k3d | embedded | embedded | port-forward | validated |
| On-premises | k3s/RKE2/Talos | embedded | embedded | nginx + cert-manager | validated |
| AWS | EKS | RDS PG16 | S3 + IRSA | ALB + ACM | validated |
| GCP | GKE | Cloud SQL | GCS interop | GCLB | validated |
| Azure | AKS | Flexible Server | native Blob | nginx + cert-manager | validated |
| Magalu | MKE | DBaaS or embedded | Object Storage | nginx + LB addon | experimental |

:::note
"Validated" means the full E2E ran on a real account: simple upload, multipart
upload, presigned, analysis, media, rate limiting, and `helm test`. Detailed
status is in [Per-cloud verification](/provisioning/verification/).
:::

## Requirements per target

Terraform **>= 1.11** is required: the Magalu provider uses *write-only*
attributes for the database user and password.

| Target | Terraform | Local tools |
|---|---|---|
| Local | no | docker, kind, helm, kubectl |
| On-premises | no (cloud-init) | helm, kubectl, cluster access |
| AWS | yes | terraform, aws, helm, kubectl |
| GCP | yes | terraform, gcloud, helm, kubectl |
| Azure | yes | terraform, az, helm, kubectl |
| Magalu | yes | terraform, mgc (optional), helm, kubectl |

## Flow

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

The wizard asks for target, database, object storage, TLS, and SSO, generates
`values.yaml`, `terraform.tfvars`, the Secret, and a `runbook.md`, and then runs
Terraform and Helm in the correct order.

## What is created

```text
deploy/environments/<env>/
  answers.yaml       respostas (sem segredos)
  values.yaml        valores do Helm
  terraform.tfvars   variáveis do stack
  secrets.env        segredos (600)
  runbook.md         sequência e checklist
  state.json         alvo, hash e timestamp
  render.yaml        manifesto do último plan
  outputs.json       outputs do Terraform (bucket, endpoint, anotações)
```

## Architecture choices

- **Database**: RDS/Cloud SQL/Flexible Server in the cloud; embedded StatefulSet
  locally/on-premises.
- **Storage**: S3-compatible on AWS/GCP/Magalu; native `azure` backend on Azure;
  embedded MinIO in the lab.
- **Migrations**: Helm hook Job, never on API start.
- **No RWX**: with S3/Azure, `media.mode=emptyDir` and logs in object storage.

## Next steps

- [Provisioning wizard](/provisioning/wizard/)
- [Per-cloud credentials](/provisioning/credentials/)
- [Per-cloud verification](/provisioning/verification/)
