---
title: Credenciais por nuvem
description: Autentique as CLIs oficiais sem gravar segredos no repositório.
---

O wizard usa as **CLIs oficiais** para autenticar. Segredos nunca entram em
`answers.yaml`.

## Forma rápida

```bash
./scripts/cloud-setup.sh --cloud aws      # azure | gcp | magalu
eval "$(./scripts/cloud-env.sh aws)"      # exporta no shell atual (opcional)
./scripts/cloud-setup.sh --check          # permissões + login
```

Os valores ficam em `.secrets/<nuvem>.env` com diretório `700` e arquivos `600`.
O diretório é ignorado pelo Git. O `provision.py` carrega o arquivo
automaticamente pelo alvo do ambiente.

Para desligar o auto-load:

```bash
python3 scripts/provision.py apply --env prod --no-credentials
```

## Variáveis por alvo

| Alvo | Variáveis |
|---|---|
| AWS | `AWS_PROFILE` (SSO) ou `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` |
| GCP | `GOOGLE_APPLICATION_CREDENTIALS` e `TF_VAR_project_id` |
| Azure | `ARM_CLIENT_ID`, `ARM_CLIENT_SECRET`, `ARM_TENANT_ID`, `ARM_SUBSCRIPTION_ID` |
| Magalu | `TF_VAR_mgc_api_key` e `TF_VAR_mgc_key_pair_id`/`TF_VAR_mgc_key_pair_secret` |

## Escopos mínimos

| Nuvem | Permissões |
|---|---|
| AWS | VPC, EKS, RDS, S3, IAM, ELB, ECR |
| GCP | GKE, Cloud SQL, Storage, IAM, Artifact Registry |
| Azure | Contributor na subscription, ACR, AKS |
| Magalu | MKE, DBaaS, Object Storage, rede; Container Registry [Write] se for publicar imagem |

## Boas práticas

1. Use SSO ou credenciais temporárias sempre que possível.
2. Nunca cole chaves em issue, PR ou chat.
3. Rotacione credenciais após a validação.
4. Prefira roles com escopo no recurso (IRSA/Workload Identity) em runtime.
5. Verifique com `./scripts/cloud-setup.sh --check` antes do `plan`.

## CI

O CI **nunca** recebe credenciais de nuvem. Os jobs usam SQLite, Azurite e
`kind`. Um teste de guarda falha se um workflow referenciar `AWS_*`, `ARM_*`,
`GOOGLE_*` ou `TF_VAR_mgc_*`.

## Próximos passos

- [Wizard](/provisioning/wizard/)
- [Verificação por nuvem](/provisioning/verification/)
