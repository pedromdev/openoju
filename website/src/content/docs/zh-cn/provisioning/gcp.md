---
title: GCP
description: 部署 GKE、Cloud SQL、GCS interop 和 Workload Identity。
---

GKE + Cloud SQL + GCS（互操作模式）+ GCLB。

## 前提条件

- 已启用 GKE、Cloud SQL、Storage 和 IAM API 的项目。
- `gcloud auth application-default login`。
- Terraform >= 1.11、`helm`、`kubectl`。
- Ingress 所需的全局静态 IP 和托管证书。
- 已安装 `gke-gcloud-auth-plugin`：

```bash
gcloud components install gke-gcloud-auth-plugin
```

没有该插件时，`gcloud container clusters get-credentials` 可以运行，但任何
`kubectl` 命令都会失败。`provision.py doctor` 会检查它是否存在。

## 基础设施

```bash
python3 scripts/provision.py init --env prod --target gcp
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

该栈会创建 VPC、GKE（Autopilot 或带 `app` 节点池的 Standard）、Cloud SQL
Postgres、带 CORS 的 GCS 存储桶、具有 Workload Identity 的 service account，
以及供 S3 SDK 使用的 HMAC key。

## 验证成本与规格

如需低成本验证：

```yaml
system_node_count: 1
machine_type: e2-standard-2
node_count: 1
db_instance: db-f1-micro
db_authorized_networks: ["0.0.0.0/0"]   # somente validação
```

区域级集群的控制平面免费。Cloud SQL `db-f1-micro` 是共享核心规格。从 2026
年起，Cloud SQL 默认以 `ENTERPRISE_PLUS` 创建，该版本不接受共享层级；栈固定
`edition = "ENTERPRISE"`（可通过 `db_edition` 调整）。

:::caution
GKE 和 Cloud SQL 要求**已开通**的结算账户。已关闭的账户在
`gcloud billing accounts list` 中显示为 `open: false`，项目会处于
`billingEnabled: false`。请重新开通并关联：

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

该栈会向节点 service account 授予 `roles/artifactregistry.reader`。

## 将 GCS 用作 S3

```bash
OJU_STORAGE_BACKEND=s3
OJU_S3_ENDPOINT=https://storage.googleapis.com
OJU_S3_INTERNAL_ENDPOINT=https://storage.googleapis.com
OJU_S3_REGION=auto
OJU_S3_ACCESS_KEY=<hmac access id>
OJU_S3_SECRET_KEY=<hmac secret>
```

代码使用 `addressing_style: path`，并禁用 botocore 的可选校验和
（`x-amz-checksum-*`），因为 GCS 会以 `SignatureDoesNotMatch` 拒绝这些
校验和。

已知限制：`put_bucket_cors` 可能因存储桶策略而被拒绝。CORS 由 Terraform
应用；运行时的失败会被忽略。

## Workload Identity

```yaml
serviceAccount:
  annotations:
    iam.gke.io/gcp-service-account: openoju@<project>.iam.gserviceaccount.com
```

## Ingress

预设使用 `ingressClassName: gce` 和托管证书。如需使用 `ingress-nginx`，请
更换类并使用 cert-manager。

## Destroy

- **存储桶**：GCS 拒绝删除包含对象的存储桶。请使用
  `bucket_force_destroy: true` 或提前清空。
- **Cloud SQL**：provider 会在实例之前尝试删除数据库和用户，如果存在连接
  则会失败。请停止 Pod，必要时直接删除实例：

```bash
gcloud sql instances delete <instancia> --quiet
```

## 下一步

- [按云平台验证](/provisioning/verification/)
- [Kubernetes 与 Helm](/operations/kubernetes/)
