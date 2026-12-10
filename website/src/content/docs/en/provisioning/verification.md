---
title: Per-cloud verification
description: First-run checklist and validation status per provider.
---

Use this checklist on an environment's first run and record the result. The goal
is to prove that database, storage, ingress, and analysis work end to end before
releasing it for use.

## Before apply

```bash
python3 scripts/provision.py doctor --env <env>
python3 scripts/provision.py plan   --env <env>
```

Review:

- [ ] `terraform plan` without unexpected `destroy`/`replace`
- [ ] VPC CIDR does not collide with the local network
- [ ] bucket name is unique in the account
- [ ] `render.yaml` shows `OJU_S3_CREATE_BUCKET: "false"`
- [ ] `render.yaml` shows `OJU_RATE_LIMIT_BACKEND: postgres` with 2+ replicas
- [ ] vCPU quota limits accommodate the node pools

## After apply

```bash
kubectl -n <ns> get pods
kubectl -n <ns> get jobs
helm test <release> -n <ns>
kubectl -n <ns> logs deploy/<release>-openoju-api --tail=100
```

- [ ] pods `Ready`; migrations Job `Complete`
- [ ] `/api/health` returns `ok`
- [ ] initial setup accepted with the token from the Secret
- [ ] local login works
- [ ] 5 MB upload completes
- [ ] analysis job completes
- [ ] `/api/v1/jobs/{id}/log` responds
- [ ] signed object URL opens in the browser (CORS + DNS)
- [ ] `terraform destroy` cleans everything up

## Commands per provider

### AWS

```bash
aws eks update-kubeconfig --name <cluster> --region <region>
kubectl get ingress -n <ns>   # ADDRESS do ALB
aws s3api get-bucket-cors --bucket <bucket>
aws rds describe-db-instances --db-instance-identifier <id> \
  --query 'DBInstances[0].Endpoint'
```

### GCP

```bash
gcloud container clusters get-credentials <cluster> --region <region>
gcloud sql instances describe <instancia> --format='value(connectionName)'
gcloud storage buckets describe gs://<bucket> --format='value(cors_config)'
```

### Azure

```bash
az aks get-credentials -g <rg> -n <cluster>
az postgres flexible-server show -g <rg> -n <server> \
  --query fullyQualifiedDomainName
kubectl get ingress -n <ns>
```

### Magalu

```bash
mgc kubernetes cluster list
mgc dbaas instances list
mgc object-storage buckets list
kubectl get svc -n <ns>
```

## Validation status

| Target | Status | Notes |
|---|---|---|
| AWS | validated | EKS + RDS + S3 via IRSA, 2 API replicas, E2E and `helm test` green; the 5 vCPU quota required reduced nodes |
| GCP | validated | Zonal GKE + Cloud SQL `db-f1-micro` + GCS interop; billing reopened and auth plugin required |
| Azure | validated | AKS + Flexible Server + native Blob with staged blocks and SAS; Workload Identity in the pod |
| Magalu | experimental | MKE + Object Storage + embedded Postgres; private DBaaS and provider 0.56 failing on the PUT after create |
| On-premises | validated | k3s with embedded Postgres and MinIO, VAAPI, and TLS ingress |

## Record keeping

Keep a record per environment with date, target, result, and open items. Do not
include secrets or customer data in the public record.

## Next steps

- [Wizard](/provisioning/wizard/)
- [Operational validation](/operations/validation/)
