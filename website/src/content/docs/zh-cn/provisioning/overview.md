---
title: 部署配置矩阵
description: 支持的目标、要求和验证状态。
---

OpenOju 运行在 Kubernetes 上——本地、本地部署或云端。根目录的 Compose 仅用于
开发。

## 矩阵

| 目标 | 集群 | 数据库 | 对象存储 | Ingress | 状态 |
|---|---|---|---|---|---|
| 本地 | kind/k3d | 内置 | 内置 | port-forward | 已验证 |
| 本地部署 | k3s/RKE2/Talos | 内置 | 内置 | nginx + cert-manager | 已验证 |
| AWS | EKS | RDS PG16 | S3 + IRSA | ALB + ACM | 已验证 |
| GCP | GKE | Cloud SQL | GCS interop | GCLB | 已验证 |
| Azure | AKS | Flexible Server | 原生 Blob | nginx + cert-manager | 已验证 |
| Magalu | MKE | DBaaS 或内置 | Object Storage | nginx + LB addon | 实验性 |

:::note
“已验证”表示完整 E2E 已在真实账户中运行：简单上传、分片上传、预签名、分析、
媒体、速率限制和 `helm test`。详细状态见
[按云平台验证](/provisioning/verification/)。
:::

## 各目标的要求

必须使用 Terraform **>= 1.11**：Magalu provider 使用 *write-only* 属性存储
数据库用户名和密码。

| 目标 | Terraform | 本地工具 |
|---|---|---|
| 本地 | 否 | docker、kind、helm、kubectl |
| 本地部署 | 否（cloud-init） | helm、kubectl、集群访问权限 |
| AWS | 是 | terraform、aws、helm、kubectl |
| GCP | 是 | terraform、gcloud、helm、kubectl |
| Azure | 是 | terraform、az、helm、kubectl |
| Magalu | 是 | terraform、mgc（可选）、helm、kubectl |

## 流程

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

向导会询问目标、数据库、对象存储、TLS 和 SSO，生成 `values.yaml`、
`terraform.tfvars`、Secret 和 `runbook.md`，然后按正确顺序执行 Terraform 和
Helm。

## 创建的内容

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

## 架构选择

- **数据库**：云端使用 RDS/Cloud SQL/Flexible Server；本地/本地部署使用内置
  StatefulSet。
- **存储**：AWS/GCP/Magalu 使用 S3 兼容存储；Azure 使用原生 `azure` 后端；
  实验室使用内置 MinIO。
- **迁移**：Helm Hook Job，绝不在 API 启动时执行。
- **无 RWX**：使用 S3/Azure 时，`media.mode=emptyDir`，日志写入对象存储。

## 下一步

- [部署配置向导](/provisioning/wizard/)
- [各云平台凭据](/provisioning/credentials/)
- [按云平台验证](/provisioning/verification/)
