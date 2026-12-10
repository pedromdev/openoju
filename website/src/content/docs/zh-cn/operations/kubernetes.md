---
title: Kubernetes 与 Helm
description: 安装加固 Chart、选择预设并了解数据库迁移。
---

Chart 位于 `deploy/helm/openoju`，涵盖 API、Worker、Dispatcher、维护任务、迁移、
Ingress、PDB、NetworkPolicy 以及带 IRSA/Workload Identity 的 ServiceAccount。

## 快速安装

```bash
helm upgrade --install openoju deploy/helm/openoju \
  --namespace openoju --create-namespace \
  -f deploy/helm/openoju/values-minimal.yaml
```

`minimal` 预设启动内置 Postgres 和 MinIO，并通过 `secrets.create=true` 生成
Secret。适合单节点评估。

## 预设

| 文件 | 目标 | 数据库 | 对象存储 | VAAPI |
|---|---|---|---|---|
| `values-minimal.yaml` | 实验室 | 内置 | 内置 | 否 |
| `values-onprem.yaml` | k3s/RKE2/Talos | 内置 | 内置 | 是 |
| `values-aws.yaml` | EKS | RDS | S3 + IRSA | 否 |
| `values-gcp.yaml` | GKE | Cloud SQL | GCS (interop) | 否 |
| `values-azure.yaml` | AKS | Flexible Server | 集群内 MinIO | 否 |
| `values-magalu.yaml` | MKE（实验性） | DBaaS | Object Storage | 否 |

云预设假设 Terraform 已创建数据库、存储桶和角色。使用[向导](/provisioning/wizard/)
根据输出生成 `values.yaml`。

## Secret

生产环境中，Secret 在 Chart 之外创建：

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

`secrets.create=true` 使用 `randAlphaNum` 生成密钥，并通过 `lookup` 保留已有
密钥。仅在开发环境中使用：不带 `--keep-history` 的 `helm uninstall` 会删除
Secret。

## 迁移

`alembic upgrade head` 在 Hook Job 中运行。API 启动时**不会**执行迁移，因此
`replicaCount.api` 可以大于 1 而不会产生迁移竞争。

当 Secret 已存在且数据库为外部时，Hook 为 `pre-install,pre-upgrade`。以下情况
会变为 `post-install,pre-upgrade`：

- `secrets.create=true`（dev/minimal）— Secret 仅在 Release 存在时创建；或
- `postgresql.enabled=true` — Postgres 的 Service 只有在 StatefulSet 之后才
  存在。

在这些情况下，API 会在迁移之前启动，并可能在 Job 完成前重启几次。

禁用迁移：

```bash
--set migrations.enabled=false
```

## 存储与卷

| 卷 | 模式 | 使用场景 |
|---|---|---|
| `media.mode=pvc` | PVC | 后端为 `local`；需要共享卷（RWX） |
| `media.mode=emptyDir` | 临时 | 后端为 S3/GCS/Azure；每个 Pod 的临时草稿 |
| `data.mode=emptyDir` | 临时 | 建议配合 S3 使用，因为任务日志写入存储桶 |

`emptyDir.sizeLimit` 必须能容纳分片上传导入的最大视频
（`OJU_UPLOAD_MAX_BYTES`）。

## 高可用

| 项目 | 要求 |
|---|---|
| `replicaCount.api > 1` | `OJU_RATE_LIMIT_BACKEND=postgres` |
| `replicaCount.worker > 1` | 无（队列使用 `SKIP LOCKED`） |
| `pdb.enabled=true` | 组件的 `replicaCount` > 1 |
| RWX | 仅当 `media.mode=pvc` 时需要 |

## VAAPI

`vaapi.enabled=true` 通过 `hostPath` 挂载 `/dev/dri` 并添加
`supplementalGroups`。在云环境中保持 `false`：Worker 会回退到 CPU，并避免
Pod 卡在 `Pending`。

## 验证

```bash
helm test openoju -n openoju
```

该测试从集群内部访问 `/api/health`，接受 `ok` 或 `degraded`。

## 安装 Hook 失败

如果首次 `install` 在 Hook 中失败，Release 会处于 `failed` 状态。后续的
`helm upgrade --install` 会在资源之前运行 **pre-upgrade** Hook——使用内置
Postgres 时会重复该错误。重试之前：

```bash
helm uninstall <release> -n <ns>
kubectl -n <ns> delete job <release>-openoju-migrate --ignore-not-found
```

## 各云服务商说明

- **AWS**：为 ServiceAccount 注解 IRSA 角色；ALB 需要较高的 `idle_timeout`
  以支持长时间下载。
- **GCP**：互操作模式下的 GCS 需要 HMAC key 和 `addressing_style: path`；
  使用 `OJU_S3_REGION=auto`。
- **Azure**：Blob 不是 S3；预设使用原生 `azure` 后端和 Workload Identity。
- **Magalu**：没有 RWX；保持 `media.mode=emptyDir` 和
  `OJU_STORAGE_BACKEND=s3`。

## 下一步

- [生产部署](/operations/deployment/)
- [备份](/operations/backup/)
- [升级](/operations/upgrade/)
