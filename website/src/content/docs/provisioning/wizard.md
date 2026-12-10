---
title: Wizard de provisionamento
description: Use init, doctor, plan, apply e destroy para criar um ambiente.
---

`scripts/provision.py` é stdlib puro: roda com `python3` sem venv.

## Comandos

| Comando | Função |
|---|---|
| `init` | perguntas e geração do ambiente |
| `doctor` | confere binários, kubeconfig, credenciais e arquivos |
| `render` | regenera `values.yaml` a partir de `answers.yaml` |
| `plan` | `terraform plan` + `helm template` (grava `render.yaml`) |
| `apply` | Terraform → Secret → `helm upgrade` → rollout → `helm test` |
| `destroy` | `helm uninstall` + `terraform destroy` (exige digitar o nome) |

## Flags

```text
--env/-e NOME        ambiente (default: dev)
--target             local|onprem|aws|azure|gcp|magalu
--answers ARQUIVO    respostas prontas (modo não interativo)
--yes/-y             aceita todos os defaults
--force              sobrescreve ambiente existente
--verbose/-v         mais saída
--no-credentials     não carrega .secrets/<alvo>.env
```

## Fluxo recomendado

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

`plan` grava `render.yaml` com o manifesto do Helm e o plano do Terraform.
Revise antes do `apply`.

## Modo não interativo

```bash
cp deploy/environments/prod/answers.yaml /tmp/answers.yaml
python3 scripts/provision.py init --env prod --answers /tmp/answers.yaml --yes
```

`answers.yaml` nunca contém segredos; `secrets.env` nunca é versionado.

## Idempotência

- `init` e `render` preservam segredos existentes: só chaves ausentes são
  geradas.
- `apply` reaplica o Secret com `kubectl apply`; para rotacionar um segredo,
  edite `secrets.env` e rode `apply`.
- `outputs.json` guarda valores que só o Terraform conhece (bucket, endpoint,
  anotações de IRSA/Workload Identity). `render` reaplica esse arquivo, então
  regenerar os values não perde o bucket real.

## Destroy

`destroy` pede confirmação digitando o nome do ambiente. Ele tolera um cluster
já removido: se o `helm uninstall` não alcançar o API server, avisa e segue para
o `terraform destroy` do restante.

:::caution
O `destroy` apaga banco, bucket e volumes. Faça backup antes. Em GCP, o bucket
precisa de `bucket_force_destroy: true` ou de ser esvaziado antes.
:::

## Doctor

O `doctor` verifica:

- binários (`terraform`, `helm`, `kubectl`, CLIs de nuvem);
- plugin `gke-gcloud-auth-plugin` no GCP;
- credenciais carregadas de `.secrets/<alvo>.env` ou do shell;
- kubeconfig e acesso ao cluster;
- arquivos de ambiente e permissões.

Rode antes do `plan`; ele falha cedo com mensagem acionável.

## Próximos passos

- [Credenciais por nuvem](/provisioning/credentials/)
- [Verificação por nuvem](/provisioning/verification/)
