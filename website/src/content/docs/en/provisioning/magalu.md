---
title: Magalu Cloud
description: Provision MKE, DBaaS, and Object Storage on the experimental target.
---

MKE (Magalu Kubernetes Engine) + DBaaS PostgreSQL + Object Storage.

:::caution
**Experimental.** The `MagaluCloud/mgc` provider evolves quickly and the target has
structural constraints. Run `plan`, review the `terraform plan`, and record the
result in [Verification](/provisioning/verification/).
:::

## Prerequisites

- API key with MKE, DBaaS, Object Storage, and network scopes.
- Terraform >= 1.11 with the `MagaluCloud/mgc` provider (the stack pins the
  version).
- The `mgc` CLI is optional; Terraform covers creation.
- `ingress-nginx` and `cert-manager` in the cluster.

## What Magalu offers

| Resource | Use in OpenOju |
|---|---|
| Kubernetes Engine (MKE) | cluster and node pools |
| DBaaS PostgreSQL | `OJU_DATABASE_URL` |
| Object Storage (S3) | media and log bucket |
| Load Balancer as a Service | ingress exposure |
| Container Registry | alternative to ghcr for images |

## DBaaS: private network and provider bug

DBaaS only exposes a **PRIVATE** address, and MKE is created on another network.
Without peering or a shared subnet, the pod cannot reach the database. In
addition, provider 0.56 creates the instance and then fails on a subsequent `PUT`
with `400 Invalid HTTP request`, leaving the instance orphaned.

Practical consequences:

- To **validate** the cluster + Object Storage, use embedded Postgres:
  `database: bundled`.
- For production with DBaaS, create the cluster with `subnet_ids` from the same
  network as the database (or configure peering).
- If the provider fails on the `PUT`, import the instance
  (`terraform import 'mgc_dbaas_instances.this[0]' <id>`) or delete it through the
  console after it leaves `CREATING`.

## Node pool: VM flavor

The `mgc_kubernetes_flavor` data source returns names in the
`cloud-k8s.gp1.small` format, which the node pool API rejects. Use a VM type:

```yaml
mgc_node_flavor: BV2-4-100   # 2 vCPU, 4 GB, 100 GB
```

List valid ones with `mgc virtual-machine machine-types list`.

## DBaaS: explicit engine and type

Provider 0.56 paginates `instance-types` up to an offset the API rejects. To avoid
pagination, set them explicitly:

```yaml
db_engine_version: "17"      # postgresql 15/16/17 ACTIVE
db_instance: BV1-4-10        # label do tipo, não o name
```

For `cloud-dbas-pgs-bv-i1-c1-r4-d10`, the label is `BV1-4-10`. List them with:

```bash
mgc dbaas instance-types list \
  --engine-id <uuid-do-postgres> --status ACTIVE \
  --compatible-product SINGLE_INSTANCE
```

## Image

The Magalu registry requires the **Container Registry [Write]** scope on the API
key; without it, `registries create` returns `403`. Alternatives:

1. create a new API key with the scope and publish to
   `<registry>.registry.br-se1.magalu.cloud`;
2. use an ephemeral public registry for validation:

```bash
docker tag openoju:local ttl.sh/openoju-val:24h
docker push ttl.sh/openoju-val:24h
```

```yaml
image_repository: ttl.sh/openoju-val
image_tag: "24h"
```

## Infrastructure

```bash
python3 scripts/provision.py init --env prod --target magalu
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

## No RWX

Magalu does not offer a `ReadWriteMany` volume. Therefore:

- `media.mode=emptyDir` and `data.mode=emptyDir`;
- `OJU_STORAGE_BACKEND=s3` is mandatory;
- job logs go to object storage, so the API serves
  `/api/v1/jobs/{id}/log` from any replica.

## S3 endpoint

```bash
OJU_S3_ENDPOINT=https://br-se1.magaluobjects.com
OJU_S3_INTERNAL_ENDPOINT=https://br-se1.magaluobjects.com
OJU_S3_REGION=br-se1
OJU_S3_CREATE_BUCKET=false
```

Confirm that the generated presigned URL opens in the browser: the bucket needs
CORS with the public origin and HTTPS access.

## Load balancer

The MKE addon can expose a `Service type=LoadBalancer`. The preset uses
`ingress-nginx` with an internal Service and the LB in front; adjust it to match
the cluster addon.

## Next steps

- [Per-cloud verification](/provisioning/verification/)
- [Kubernetes and Helm](/operations/kubernetes/)
