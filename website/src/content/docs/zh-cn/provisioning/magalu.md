---
title: Magalu Cloud
description: 在实验性目标上部署 MKE、DBaaS 和 Object Storage。
---

MKE（Magalu Kubernetes Engine）+ DBaaS PostgreSQL + Object Storage。

:::caution
**实验性。** `MagaluCloud/mgc` provider 迭代很快，且该目标存在结构性限制。请
运行 `plan`、检查 `terraform plan`，并将结果记录在
[验证](/provisioning/verification/)中。
:::

## 前提条件

- 具有 MKE、DBaaS、Object Storage 和网络作用域的 API key。
- Terraform >= 1.11，带 `MagaluCloud/mgc` provider（栈固定版本）。
- `mgc` CLI 为可选；Terraform 可覆盖创建过程。
- 集群中的 `ingress-nginx` 和 `cert-manager`。

## Magalu 中可用的资源

| 资源 | 在 OpenOju 中的用途 |
|---|---|
| Kubernetes Engine (MKE) | 集群和节点池 |
| DBaaS PostgreSQL | `OJU_DATABASE_URL` |
| Object Storage (S3) | 媒体和日志存储桶 |
| Load Balancer as a Service | Ingress 对外暴露 |
| Container Registry | 作为 ghcr 的替代镜像仓库 |

## DBaaS：私有网络与 provider 缺陷

DBaaS 仅暴露 **PRIVATE** 地址，而 MKE 创建在另一网络中。没有 peering 或共享
子网时，Pod 无法访问数据库。此外，provider 0.56 创建实例后会在随后的 `PUT`
中失败并返回 `400 Invalid HTTP request`，使实例成为孤儿。

实际影响：

- 如需**验证**集群 + Object Storage，请使用内置 Postgres：
  `database: bundled`。
- 生产环境使用 DBaaS 时，请使用与数据库同一网络的 `subnet_ids` 创建集群
  （或配置 peering）。
- 如果 provider 在 `PUT` 中失败，请导入实例
  （`terraform import 'mgc_dbaas_instances.this[0]' <id>`），或在实例退出
  `CREATING` 后通过控制台删除。

## 节点池：VM flavor

`mgc_kubernetes_flavor` data source 返回 `cloud-k8s.gp1.small` 格式的名称，
节点池 API 会拒绝该格式。请使用 VM 类型：

```yaml
mgc_node_flavor: BV2-4-100   # 2 vCPU, 4 GB, 100 GB
```

使用 `mgc virtual-machine machine-types list` 列出有效类型。

## DBaaS：显式指定引擎和类型

provider 0.56 对 `instance-types` 的分页会到达 API 拒绝的偏移量。为避免分页，
请显式指定：

```yaml
db_engine_version: "17"      # postgresql 15/16/17 ACTIVE
db_instance: BV1-4-10        # label do tipo, não o name
```

对于 `cloud-dbas-pgs-bv-i1-c1-r4-d10`，label 为 `BV1-4-10`。使用以下命令
列出：

```bash
mgc dbaas instance-types list \
  --engine-id <uuid-do-postgres> --status ACTIVE \
  --compatible-product SINGLE_INSTANCE
```

## 镜像

Magalu registry 要求 API key 具有 **Container Registry [Write]** 作用域；
否则 `registries create` 会返回 `403`。可选方案：

1. 创建具有该作用域的新 API key，并发布到
   `<registry>.registry.br-se1.magalu.cloud`；
2. 验证时使用临时公共 registry：

```bash
docker tag openoju:local ttl.sh/openoju-val:24h
docker push ttl.sh/openoju-val:24h
```

```yaml
image_repository: ttl.sh/openoju-val
image_tag: "24h"
```

## 基础设施

```bash
python3 scripts/provision.py init --env prod --target magalu
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

## 无 RWX

Magalu 不提供 `ReadWriteMany` 卷。因此：

- `media.mode=emptyDir` 和 `data.mode=emptyDir`；
- 必须设置 `OJU_STORAGE_BACKEND=s3`；
- 任务日志写入对象存储，因此 API 可从任意副本提供
  `/api/v1/jobs/{id}/log`。

## S3 端点

```bash
OJU_S3_ENDPOINT=https://br-se1.magaluobjects.com
OJU_S3_INTERNAL_ENDPOINT=https://br-se1.magaluobjects.com
OJU_S3_REGION=br-se1
OJU_S3_CREATE_BUCKET=false
```

确认生成的预签名 URL 可在浏览器中打开：存储桶需要为公开来源配置 CORS，并
支持通过 HTTPS 访问。

## 负载均衡器

MKE 的 addon 可以暴露 `Service type=LoadBalancer`。预设使用
`ingress-nginx`，Service 为内部类型，LB 位于其前方；请根据集群 addon 调整。

## 下一步

- [按云平台验证](/provisioning/verification/)
- [Kubernetes 与 Helm](/operations/kubernetes/)
