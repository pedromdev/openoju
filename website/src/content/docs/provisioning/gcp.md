---
title: GCP
description: Provisione GKE, Cloud SQL, GCS interop e Workload Identity.
---

GKE + Cloud SQL + GCS (modo interoperabilidade) + GCLB.

## Pré-requisitos

- Projeto com APIs de GKE, Cloud SQL, Storage e IAM habilitadas.
- `gcloud auth application-default login`.
- Terraform >= 1.11, `helm`, `kubectl`.
- IP global estático e certificado gerenciado para o Ingress.
- `gke-gcloud-auth-plugin` instalado:

```bash
gcloud components install gke-gcloud-auth-plugin
```

Sem o plugin, `gcloud container clusters get-credentials` funciona, mas qualquer
`kubectl` falha. O `provision.py doctor` verifica a presença dele.

## Infraestrutura

```bash
python3 scripts/provision.py init --env prod --target gcp
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

O stack cria VPC, GKE (Autopilot ou Standard com node pool `app`), Cloud SQL
Postgres, bucket GCS com CORS, service account com Workload Identity e HMAC key
para o SDK S3.

## Custo e tamanhos para validação

Para uma validação barata:

```yaml
system_node_count: 1
machine_type: e2-standard-2
node_count: 1
db_instance: db-f1-micro
db_authorized_networks: ["0.0.0.0/0"]   # somente validação
```

Cluster zonal tem control plane gratuito. Cloud SQL `db-f1-micro` é shared-core.
Desde 2026 o Cloud SQL cria em `ENTERPRISE_PLUS` por padrão, que rejeita tiers
compartilhados; o stack fixa `edition = "ENTERPRISE"` (ajustável em
`db_edition`).

:::caution
GKE e Cloud SQL exigem conta de faturamento **aberta**. Conta fechada aparece com
`open: false` em `gcloud billing accounts list` e o projeto fica com
`billingEnabled: false`. Reabra e vincule:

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

O stack concede `roles/artifactregistry.reader` à service account dos nós.

## GCS como S3

```bash
OJU_STORAGE_BACKEND=s3
OJU_S3_ENDPOINT=https://storage.googleapis.com
OJU_S3_INTERNAL_ENDPOINT=https://storage.googleapis.com
OJU_S3_REGION=auto
OJU_S3_ACCESS_KEY=<hmac access id>
OJU_S3_SECRET_KEY=<hmac secret>
```

O código usa `addressing_style: path` e desativa checksums opcionais do botocore
(`x-amz-checksum-*`), que o GCS rejeita com `SignatureDoesNotMatch`.

Limitação conhecida: `put_bucket_cors` pode ser recusado dependendo da política
do bucket. O CORS é aplicado pelo Terraform; falhas em runtime são ignoradas.

## Workload Identity

```yaml
serviceAccount:
  annotations:
    iam.gke.io/gcp-service-account: openoju@<project>.iam.gserviceaccount.com
```

## Ingress

O preset usa `ingressClassName: gce` com certificado gerenciado. Para usar
`ingress-nginx`, troque a classe e use cert-manager.

## Destroy

- **Bucket**: o GCS recusa remoção com objetos. Use
  `bucket_force_destroy: true` ou esvazie antes.
- **Cloud SQL**: o provider tenta apagar database e usuário antes da instância e
  falha se houver conexões. Pare os pods e, se necessário, apague a instância
  direto:

```bash
gcloud sql instances delete <instancia> --quiet
```

## Próximos passos

- [Verificação por nuvem](/provisioning/verification/)
- [Kubernetes e Helm](/operations/kubernetes/)
