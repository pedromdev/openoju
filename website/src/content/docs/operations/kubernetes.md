---
title: Kubernetes e Helm
description: Instale o chart endurecido, escolha o preset e entenda as migrations.
---

O chart fica em `deploy/helm/openoju` e cobre API, worker, dispatcher,
maintenance, migrations, ingress, PDB, NetworkPolicy e ServiceAccount com
IRSA/Workload Identity.

## Instalação rápida

```bash
helm upgrade --install openoju deploy/helm/openoju \
  --namespace openoju --create-namespace \
  -f deploy/helm/openoju/values-minimal.yaml
```

O preset `minimal` sobe Postgres e MinIO embutidos e gera o Secret com
`secrets.create=true`. Bom para avaliação em um único nó.

## Presets

| Arquivo | Alvo | Banco | Object storage | VAAPI |
|---|---|---|---|---|
| `values-minimal.yaml` | laboratório | embutido | embutido | não |
| `values-onprem.yaml` | k3s/RKE2/Talos | embutido | embutido | sim |
| `values-aws.yaml` | EKS | RDS | S3 + IRSA | não |
| `values-gcp.yaml` | GKE | Cloud SQL | GCS (interop) | não |
| `values-azure.yaml` | AKS | Flexible Server | MinIO no cluster | não |
| `values-magalu.yaml` | MKE (experimental) | DBaaS | Object Storage | não |

Os presets de nuvem esperam que o Terraform já tenha criado banco, bucket e
role. Use o [wizard](/provisioning/wizard/) para gerar o `values.yaml` a partir
dos outputs.

## Secret

Em produção o Secret é criado fora do chart:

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

`secrets.create=true` gera as chaves com `randAlphaNum` e preserva as existentes
via `lookup`. Use apenas em desenvolvimento: um `helm uninstall` sem
`--keep-history` remove o Secret.

## Migrations

`alembic upgrade head` roda em um Job de hook. A API **não** migra no start,
então `replicaCount.api` pode passar de 1 sem corrida de migrations.

O hook é `pre-install,pre-upgrade` quando o Secret já existe e o banco é externo.
Ele vira `post-install,pre-upgrade` quando:

- `secrets.create=true` (dev/minimal) — o Secret só existe com o release; ou
- `postgresql.enabled=true` — o Service do Postgres só existe depois do
  StatefulSet.

Nesses casos a API sobe antes das migrations e pode reiniciar por alguns
segundos até o Job concluir.

Para desligar:

```bash
--set migrations.enabled=false
```

## Storage e volumes

| Volume | Modo | Quando usar |
|---|---|---|
| `media.mode=pvc` | PVC | backend `local`; exige volume compartilhado (RWX) |
| `media.mode=emptyDir` | efêmero | backend S3/GCS/Azure; rascunho por pod |
| `data.mode=emptyDir` | efêmero | recomendado com S3, pois logs de job vão ao bucket |

`emptyDir.sizeLimit` precisa caber o maior vídeo importado por upload em partes
(`OJU_UPLOAD_MAX_BYTES`).

## Alta disponibilidade

| Item | Requisito |
|---|---|
| `replicaCount.api > 1` | `OJU_RATE_LIMIT_BACKEND=postgres` |
| `replicaCount.worker > 1` | nenhum (fila usa `SKIP LOCKED`) |
| `pdb.enabled=true` | `replicaCount` do componente > 1 |
| RWX | apenas se `media.mode=pvc` |

## VAAPI

`vaapi.enabled=true` monta `/dev/dri` via `hostPath` e adiciona
`supplementalGroups`. Em nuvem mantenha `false`: o worker cai para CPU e evita
pods presos em `Pending`.

## Verificação

```bash
helm test openoju -n openoju
```

O teste consulta `/api/health` de dentro do cluster e aceita `ok` ou `degraded`.

## Falha em hook de install

Se o primeiro `install` falhar em um hook, o release fica `failed`. Um
`helm upgrade --install` seguinte roda hooks de **pre-upgrade** antes dos
recursos — com Postgres embutido isso repete o erro. Antes de tentar de novo:

```bash
helm uninstall <release> -n <ns>
kubectl -n <ns> delete job <release>-openoju-migrate --ignore-not-found
```

## Notas por provedor

- **AWS**: anote a ServiceAccount com a role IRSA; o ALB precisa de
  `idle_timeout` alto para downloads longos.
- **GCP**: GCS em modo interoperabilidade exige HMAC keys e
  `addressing_style: path`; use `OJU_S3_REGION=auto`.
- **Azure**: Blob não é S3; o preset usa o backend nativo `azure` com Workload
  Identity.
- **Magalu**: não há RWX; mantenha `media.mode=emptyDir` e
  `OJU_STORAGE_BACKEND=s3`.

## Próximos passos

- [Deploy em produção](/operations/deployment/)
- [Backup](/operations/backup/)
- [Upgrade](/operations/upgrade/)
