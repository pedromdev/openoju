---
title: Azure
description: Provision AKS, Flexible Server, and Azure Blob with Workload Identity.
---

AKS + Azure Database for PostgreSQL Flexible Server + native Blob Storage.

## Storage: native Blob

Azure Blob **is not S3**. The application has a native `azure` backend:

- Terraform creates a Storage Account (LRS, TLS 1.2) and a private container, and
  grants `Storage Blob Data Contributor` to the managed identity.
- On AKS, access uses **Workload Identity**: the pod carries the label
  `azure.workload.identity/use: "true"`, and the ServiceAccount has the
  `azure.workload.identity/client-id` annotation.
- Multipart upload uses **staged blocks** (`stage_block` → `commit_block_list`),
  so it works with multiple API replicas.
- Reads use **SAS**: user delegation key (preferred) → account key (fallback)
  → API streaming when there is no SAS.

```yaml
config:
  OJU_STORAGE_BACKEND: azure
  OJU_AZURE_STORAGE_ACCOUNT: <output storage_account>
  OJU_AZURE_STORAGE_CONTAINER: openoju-media
  OJU_AZURE_STORAGE_ENDPOINT: https://<account>.blob.core.windows.net
podLabels:
  azure.workload.identity/use: "true"
minio:
  enabled: false
```

`storage=bundled` still deploys MinIO in the cluster for lab use.

## Prerequisites

- `az login` with Contributor permission on the subscription.
- Terraform >= 1.11, `helm`, `kubectl`.
- `ingress-nginx` and `cert-manager` in the cluster (the stack can install them).

## Infrastructure

```bash
python3 scripts/provision.py init --env prod --target azure
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

The stack creates the Resource Group, VNet, AKS with `system` and `app` node
pools, Flexible Server Postgres, and the managed identities.

## vCPU quota

Evaluation subscriptions usually have **4 regional vCPUs**. To validate:

```yaml
system_node_count: 1
node_count: 1
db_instance: B_Standard_B1ms
```

With `Standard_D2ds_v4` in both pools, that is 4 vCPUs. Evaluation subscriptions
may not allow the `v5` family in `brazilsouth`; the error
`The VM size ... is not allowed` lists the valid SKUs.

## ACR and image

The ACR is not created by the stack; the image must exist before Helm:

```bash
RG=openoju-val-images
ACR=openojuval$(python3 -c 'import secrets;print(secrets.token_hex(3))')

az group create -n "$RG" -l brazilsouth
az acr create -g "$RG" -n "$ACR" --sku Basic --admin-enabled false
az acr login -n "$ACR"
docker build --platform linux/amd64 -t "$ACR.azurecr.io/openoju:val" .
docker push "$ACR.azurecr.io/openoju:val"
```

```yaml
azure_acr_name: <acr>
azure_acr_resource_group: openoju-val-images
image_repository: <acr>.azurecr.io/openoju
image_tag: val
```

The stack creates the `AcrPull` role for the kubelet identity, so neither
`imagePullSecrets` nor `--attach-acr` is needed.

:::note
On an evaluation subscription, `az acr build` (ACR Tasks) is usually blocked with
`TasksOperationsNotAllowed`. Use `docker push`. If the
`<acr>.azurecr.io` domain does not resolve locally right after creation, publish
from a container with explicit DNS via `skopeo`.
:::

## StorageClass

The preset uses `managed-csi` (Azure Disk). For a larger MinIO, prefer
`managed-csi-premium` and adjust `minio.persistence.storageClassName`.

## Destroy

`terraform destroy` removes the Resource Group and the managed resources. The
container must be empty, or the stack needs permission to delete the Storage
Account.

## Next steps

- [Per-cloud verification](/provisioning/verification/)
- [Kubernetes and Helm](/operations/kubernetes/)
