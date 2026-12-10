---
title: AWS
description: Provision EKS, RDS Postgres, S3, and IRSA with the Terraform stack.
---

EKS + RDS Postgres + S3 + ALB.

## Prerequisites

- Credentials with permission for VPC, EKS, RDS, S3, IAM, and ELB.
- Terraform >= 1.11, `aws` CLI, `helm`, `kubectl`.
- DNS zone for the public domain.
- ACM certificate in the same region as the ALB.

## Infrastructure

```bash
python3 scripts/provision.py init --env prod --target aws
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

The `deploy/terraform/stacks/aws` stack creates:

| Resource | Detail |
|---|---|
| VPC | 3 AZs, private subnets for nodes, public subnets for the ALB |
| EKS | managed version, `system` and `app` node groups |
| Add-ons | VPC CNI, CoreDNS, EBS CSI, AWS Load Balancer Controller |
| RDS | Postgres 16, KMS, 7-day backup, optional multi-AZ |
| S3 | SSE, versioning, lifecycle, CORS, public access block |
| IRSA | role with permission only on the OpenOju bucket/prefix |

## vCPU quota

New accounts usually have **5 vCPUs** of "Running On-Demand Standard". The default
preset with 2 `system` nodes + 2 `app` nodes (`m7i.large`, 2 vCPU each) requests 8
vCPUs.

To validate without requesting an increase:

```hcl
system_node_count = 1
node_count        = 1
```

Total: 4 vCPUs. With 1 `app` node, also use `worker_replicas: 1`: two workers do
not fit alongside two API replicas. For production:

```bash
aws service-quotas request-service-quota-increase \
  --service-code ec2 --quota-code L-1216C47A --desired-value 32
```

## Image in ECR

The public image `ghcr.io/pedromdev/openoju:<tag>` exists only for releases. In new
environments, publish to ECR before Helm:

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

In `answers.yaml`:

```yaml
image_repository: <account>.dkr.ecr.<region>.amazonaws.com/openoju-val
image_tag: val
```

The node role already has `AmazonEC2ContainerRegistryReadOnly`, so
`imagePullSecrets` is not needed.

## Relevant values

- `serviceAccount.annotations` receives the IRSA role via output.
- `config.OJU_S3_ENDPOINT=https://s3.<region>.amazonaws.com`.
- `config.OJU_S3_CREATE_BUCKET=false` (bucket created by Terraform).
- `media.mode=emptyDir` and `data.mode=emptyDir`: no EFS, no RWX.
- `nodeSelector.openoju.io/pool=app` keeps the worker in the right pool.

## ALB

The `values-aws.yaml` preset already includes the annotations. Adjust
`alb.ingress.kubernetes.io/certificate-arn` and keep a high timeout:

```yaml
alb.ingress.kubernetes.io/load-balancer-attributes: idle_timeout.timeout_seconds=3600
```

## Costs

The worker needs CPU (no VAAPI). Use `c7g`/`c7i` in the `app` pool and at least 2
replicas so you do not lose the analysis SLA.

## Next steps

- [Per-cloud verification](/provisioning/verification/)
- [Kubernetes and Helm](/operations/kubernetes/)
