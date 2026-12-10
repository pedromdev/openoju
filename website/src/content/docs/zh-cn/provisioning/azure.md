---
title: Azure
description: 使用 Workload Identity 部署 AKS、Flexible Server 和 Azure Blob。
---

AKS + Azure Database for PostgreSQL Flexible Server + 原生 Blob Storage。

## 存储：原生 Blob

Azure Blob **不是 S3**。应用提供原生 `azure` 后端：

- Terraform 创建 Storage Account（LRS、TLS 1.2）、私有容器，并向托管身份授予
  `Storage Blob Data Contributor`。
- 在 AKS 中，访问使用 **Workload Identity**：Pod 带有
  `azure.workload.identity/use: "true"` 标签，ServiceAccount 带有
  `azure.workload.identity/client-id` 注解。
- 分片上传使用 **staged blocks**（`stage_block` → `commit_block_list`），
  因此可与多个 API 副本配合使用。
- 读取使用 **SAS**：user delegation key（首选）→ account key（回退）→ 无 SAS
  时通过 API 流式传输。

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

`storage=bundled` 仍会在集群中启动 MinIO，供实验室使用。

## 前提条件

- 具有订阅 Contributor 权限的 `az login`。
- Terraform >= 1.11、`helm`、`kubectl`。
- 集群中的 `ingress-nginx` 和 `cert-manager`（栈可以安装）。

## 基础设施

```bash
python3 scripts/provision.py init --env prod --target azure
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

该栈会创建 Resource Group、VNet、带 `system` 和 `app` 节点池的 AKS、
Flexible Server Postgres 以及托管身份。

## vCPU 配额

评估订阅通常有 **4 个区域 vCPU**。如需验证：

```yaml
system_node_count: 1
node_count: 1
db_instance: B_Standard_B1ms
```

两个节点池都使用 `Standard_D2ds_v4` 时为 4 vCPU。评估订阅可能不允许在
`brazilsouth` 使用 `v5` 系列；错误 `The VM size ... is not allowed` 会列出
有效的 SKU。

## ACR 与镜像

ACR 不由栈创建；镜像必须在运行 Helm 之前存在：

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

该栈会为 kubelet identity 创建 `AcrPull` 角色，因此无需 `imagePullSecrets`
或 `--attach-acr`。

:::note
在评估订阅中，`az acr build`（ACR Tasks）通常会被
`TasksOperationsNotAllowed` 阻止。请使用 `docker push`。如果创建后本地无法
立即解析 `<acr>.azurecr.io` 域名，请通过 `skopeo` 从使用显式 DNS 的容器中
发布。
:::

## StorageClass

预设使用 `managed-csi`（Azure Disk）。如需更大的 MinIO，请优先使用
`managed-csi-premium` 并调整 `minio.persistence.storageClassName`。

## Destroy

`terraform destroy` 会删除 Resource Group 及其管理的资源。容器必须为空，或者
栈必须具有删除 Storage Account 的权限。

## 下一步

- [按云平台验证](/provisioning/verification/)
- [Kubernetes 与 Helm](/operations/kubernetes/)
