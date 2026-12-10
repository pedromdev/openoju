---
title: AWS
description: 使用 Terraform 栈部署 EKS、RDS Postgres、S3 和 IRSA。
---

EKS + RDS Postgres + S3 + ALB。

## 前提条件

- 具有 VPC、EKS、RDS、S3、IAM 和 ELB 权限的凭据。
- Terraform >= 1.11、`aws` CLI、`helm`、`kubectl`。
- 公有域名对应的 DNS 区域。
- 与 ALB 同区域的 ACM 证书。

## 基础设施

```bash
python3 scripts/provision.py init --env prod --target aws
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

`deploy/terraform/stacks/aws` 栈会创建：

| 资源 | 详情 |
|---|---|
| VPC | 3 个可用区，节点使用私有子网，ALB 使用公有子网 |
| EKS | 托管版本，`system` 和 `app` 节点组 |
| Add-ons | VPC CNI、CoreDNS、EBS CSI、AWS Load Balancer Controller |
| RDS | Postgres 16、KMS、7 天备份、可选多可用区 |
| S3 | SSE、版本控制、生命周期、CORS、阻止公共访问 |
| IRSA | 仅授予 OpenOju 存储桶/前缀权限的角色 |

## vCPU 配额

新账户通常只有 **5 vCPU** 的“Running On-Demand Standard”配额。默认预设使用
2 个 `system` 节点 + 2 个 `app` 节点（`m7i.large`，每个 2 vCPU），需要
8 vCPU。

如需在不申请配额提升的情况下验证：

```hcl
system_node_count = 1
node_count        = 1
```

总计：4 vCPU。使用 1 个 `app` 节点时，还应设置 `worker_replicas: 1`：两个
Worker 无法与两个 API 副本一起容纳。生产环境：

```bash
aws service-quotas request-service-quota-increase \
  --service-code ec2 --quota-code L-1216C47A --desired-value 32
```

## ECR 中的镜像

公共镜像 `ghcr.io/pedromdev/openoju:<tag>` 仅用于正式 Release。在新环境中，
请在运行 Helm 之前发布到 ECR：

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REGION=us-east-1
REPO=openoju-val

aws ecr create-repository --repository-name "$REPO" --region "$REGION" \
  --image-scanning-configuration scanOnPush=true

aws ecr get-login-password --region "$REGION" \
  | docker login --username AWS --password-stdin "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com"

docker build --platform linux/amd64 \
  -t "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/$REPO:val" .
docker push "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/$REPO:val"
```

在 `answers.yaml` 中：

```yaml
image_repository: <account>.dkr.ecr.<region>.amazonaws.com/openoju-val
image_tag: val
```

节点角色已具有 `AmazonEC2ContainerRegistryReadOnly`，因此无需
`imagePullSecrets`。

## 相关配置值

- `serviceAccount.annotations` 通过 output 获得 IRSA 角色。
- `config.OJU_S3_ENDPOINT=https://s3.<region>.amazonaws.com`。
- `config.OJU_S3_CREATE_BUCKET=false`（存储桶由 Terraform 创建）。
- `media.mode=emptyDir` 和 `data.mode=emptyDir`：无需 EFS，无需 RWX。
- `nodeSelector.openoju.io/pool=app` 让 Worker 保持在正确的节点池中。

## ALB

`values-aws.yaml` 预设已包含注解。调整
`alb.ingress.kubernetes.io/certificate-arn` 并保持较高的超时：

```yaml
alb.ingress.kubernetes.io/load-balancer-attributes: idle_timeout.timeout_seconds=3600
```

## 成本

Worker 需要 CPU（无 VAAPI）。在 `app` 节点池中使用 `c7g`/`c7i`，并至少运行
2 个副本，以免影响分析 SLA。

## 下一步

- [按云平台验证](/provisioning/verification/)
- [Kubernetes 与 Helm](/operations/kubernetes/)
