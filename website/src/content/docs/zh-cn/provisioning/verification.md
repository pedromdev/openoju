---
title: 按云平台验证
description: 首次运行检查清单和各服务商的验证状态。
---

在环境首次运行时使用本检查清单并记录结果。目标是在开放使用之前，证明数据库、
存储、Ingress 和分析能够端到端正常工作。

## apply 之前

```bash
python3 scripts/provision.py doctor --env <env>
python3 scripts/provision.py plan   --env <env>
```

请检查：

- [ ] `terraform plan` 没有意外的 `destroy`/`replace`
- [ ] VPC CIDR 与本地网络不冲突
- [ ] 存储桶名称在账户中唯一
- [ ] `render.yaml` 显示 `OJU_S3_CREATE_BUCKET: "false"`
- [ ] 2 个以上副本时，`render.yaml` 显示 `OJU_RATE_LIMIT_BACKEND: postgres`
- [ ] vCPU 配额足以容纳节点池

## apply 之后

```bash
kubectl -n <ns> get pods
kubectl -n <ns> get jobs
helm test <release> -n <ns>
kubectl -n <ns> logs deploy/<release>-openoju-api --tail=100
```

- [ ] Pod 为 `Ready`；迁移 Job 为 `Complete`
- [ ] `/api/health` 返回 `ok`
- [ ] 使用 Secret 中的令牌完成初始设置
- [ ] 本地登录正常
- [ ] 5 MB 上传完成
- [ ] 分析任务完成
- [ ] `/api/v1/jobs/{id}/log` 有响应
- [ ] 对象签名 URL 可在浏览器中打开（CORS + DNS）
- [ ] `terraform destroy` 清理所有资源

## 各服务商命令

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

## 验证状态

| 目标 | 状态 | 说明 |
|---|---|---|
| AWS | 已验证 | 通过 IRSA 使用 EKS + RDS + S3，2 个 API 副本，E2E 和 `helm test` 均通过；5 vCPU 配额需要缩减节点 |
| GCP | 已验证 | 区域级 GKE + Cloud SQL `db-f1-micro` + GCS interop；需重新开通结算并安装认证插件 |
| Azure | 已验证 | AKS + Flexible Server + 原生 Blob，使用 staged blocks 和 SAS；Pod 使用 Workload Identity |
| Magalu | 实验性 | MKE + Object Storage + 内置 Postgres；DBaaS 为私有网络，provider 0.56 在创建后的 PUT 中失败 |
| 本地部署 | 已验证 | k3s，内置 Postgres 和 MinIO，VAAPI 和 TLS Ingress |

## 记录

为每个环境保留记录，包含日期、目标、结果和待办事项。不要在公开记录中包含
密钥或客户数据。

## 下一步

- [向导](/provisioning/wizard/)
- [运维验证](/operations/validation/)
