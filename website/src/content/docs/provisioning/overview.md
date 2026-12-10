---
title: Matriz de provisionamento
description: Alvos suportados, requisitos e status de validação.
---

O OpenOju roda em Kubernetes — local, on-premise ou em nuvem. O Compose na raiz
é apenas para desenvolvimento.

## Matriz

| Alvo | Cluster | Banco | Object storage | Ingress | Status |
|---|---|---|---|---|---|
| Local | kind/k3d | embutido | embutido | port-forward | validado |
| On-premise | k3s/RKE2/Talos | embutido | embutido | nginx + cert-manager | validado |
| AWS | EKS | RDS PG16 | S3 + IRSA | ALB + ACM | validado |
| GCP | GKE | Cloud SQL | GCS interop | GCLB | validado |
| Azure | AKS | Flexible Server | Blob nativo | nginx + cert-manager | validado |
| Magalu | MKE | DBaaS ou embutido | Object Storage | nginx + LB addon | experimental |

:::note
“Validado” significa que o E2E completo rodou em uma conta real: upload simples,
upload em partes, presigned, análise, mídia, rate limit e `helm test`. O status
detalhado fica em [Verificação por nuvem](/provisioning/verification/).
:::

## Requisitos por alvo

Terraform **>= 1.11** é obrigatório: o provider da Magalu usa atributos
*write-only* para usuário e senha do banco.

| Alvo | Terraform | Ferramentas locais |
|---|---|---|
| Local | não | docker, kind, helm, kubectl |
| On-premise | não (cloud-init) | helm, kubectl, acesso ao cluster |
| AWS | sim | terraform, aws, helm, kubectl |
| GCP | sim | terraform, gcloud, helm, kubectl |
| Azure | sim | terraform, az, helm, kubectl |
| Magalu | sim | terraform, mgc (opcional), helm, kubectl |

## Fluxo

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

O wizard pergunta alvo, banco, object storage, TLS e SSO, gera `values.yaml`,
`terraform.tfvars`, o Secret e um `runbook.md`, e então executa Terraform e Helm
na ordem correta.

## O que é criado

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

## Escolhas de arquitetura

- **Banco**: RDS/Cloud SQL/Flexible Server em nuvem; StatefulSet embutido em
  local/on-premise.
- **Storage**: S3-compatível em AWS/GCP/Magalu; backend nativo `azure` no Azure;
  MinIO embutido em laboratório.
- **Migrations**: Job de hook do Helm, nunca no start da API.
- **Sem RWX**: com S3/Azure, `media.mode=emptyDir` e logs no object storage.

## Próximos passos

- [Wizard de provisionamento](/provisioning/wizard/)
- [Credenciais por nuvem](/provisioning/credentials/)
- [Verificação por nuvem](/provisioning/verification/)
