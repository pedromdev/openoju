---
title: Azure
description: Provisione AKS, Flexible Server e Azure Blob com Workload Identity.
---

AKS + Azure Database for PostgreSQL Flexible Server + Blob Storage nativo.

## Storage: Blob nativo

O Azure Blob **não é S3**. A aplicação tem um backend nativo `azure`:

- Terraform cria um Storage Account (LRS, TLS 1.2), um container privado e
  concede `Storage Blob Data Contributor` à identidade gerenciada.
- No AKS o acesso usa **Workload Identity**: o pod leva o label
  `azure.workload.identity/use: "true"` e a ServiceAccount tem a anotação
  `azure.workload.identity/client-id`.
- Upload em partes usa **staged blocks** (`stage_block` → `commit_block_list`),
  então funciona com várias réplicas de API.
- Leitura usa **SAS**: user delegation key (preferido) → account key (fallback)
  → streaming pela API quando não há SAS.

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

`storage=bundled` ainda sobe MinIO no cluster para laboratório.

## Pré-requisitos

- `az login` com permissão de Contributor na subscription.
- Terraform >= 1.11, `helm`, `kubectl`.
- `ingress-nginx` e `cert-manager` no cluster (o stack pode instalar).

## Infraestrutura

```bash
python3 scripts/provision.py init --env prod --target azure
python3 scripts/provision.py plan  --env prod
python3 scripts/provision.py apply --env prod
```

O stack cria Resource Group, VNet, AKS com node pools `system` e `app`,
Flexible Server Postgres e as identidades gerenciadas.

## Cota de vCPU

Assinaturas de avaliação costumam ter **4 vCPUs regionais**. Para validar:

```yaml
system_node_count: 1
node_count: 1
db_instance: B_Standard_B1ms
```

Com `Standard_D2ds_v4` em ambos os pools são 4 vCPUs. Assinaturas de avaliação
podem não permitir a família `v5` em `brazilsouth`; o erro
`The VM size ... is not allowed` lista os SKUs válidos.

## ACR e imagem

O ACR não é criado pelo stack; a imagem precisa existir antes do Helm:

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

O stack cria a role `AcrPull` para a kubelet identity, então não é preciso
`imagePullSecrets` nem `--attach-acr`.

:::note
Em assinatura de avaliação, `az acr build` (ACR Tasks) costuma ser bloqueado com
`TasksOperationsNotAllowed`. Use `docker push`. Se o domínio
`<acr>.azurecr.io` não resolver localmente logo após a criação, publique de um
container com DNS explícito via `skopeo`.
:::

## StorageClass

O preset usa `managed-csi` (Azure Disk). Para MinIO maior, prefira
`managed-csi-premium` e ajuste `minio.persistence.storageClassName`.

## Destroy

O `terraform destroy` remove o Resource Group e os recursos gerenciados. O
container precisa estar vazio ou o stack precisa de permissão para apagar o
Storage Account.

## Próximos passos

- [Verificação por nuvem](/provisioning/verification/)
- [Kubernetes e Helm](/operations/kubernetes/)
