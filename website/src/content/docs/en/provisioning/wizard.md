---
title: Provisioning wizard
description: Use init, doctor, plan, apply, and destroy to create an environment.
---

`scripts/provision.py` is pure stdlib: it runs with `python3`, no venv needed.

## Commands

| Command | Purpose |
|---|---|
| `init` | questions and environment generation |
| `doctor` | checks binaries, kubeconfig, credentials, and files |
| `render` | regenerates `values.yaml` from `answers.yaml` |
| `plan` | `terraform plan` + `helm template` (writes `render.yaml`) |
| `apply` | Terraform → Secret → `helm upgrade` → rollout → `helm test` |
| `destroy` | `helm uninstall` + `terraform destroy` (requires typing the name) |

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

## Recommended flow

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

`plan` writes `render.yaml` with the Helm manifest and the Terraform plan. Review
it before `apply`.

## Non-interactive mode

```bash
cp deploy/environments/prod/answers.yaml /tmp/answers.yaml
python3 scripts/provision.py init --env prod --answers /tmp/answers.yaml --yes
```

`answers.yaml` never contains secrets; `secrets.env` is never committed.

## Idempotency

- `init` and `render` preserve existing secrets: only missing keys are generated.
- `apply` reapplies the Secret with `kubectl apply`; to rotate a secret, edit
  `secrets.env` and run `apply`.
- `outputs.json` stores values only Terraform knows (bucket, endpoint,
  IRSA/Workload Identity annotations). `render` reapplies that file, so
  regenerating the values does not lose the real bucket.

## Destroy

`destroy` asks for confirmation by typing the environment name. It tolerates an
already removed cluster: if `helm uninstall` cannot reach the API server, it warns
and proceeds to `terraform destroy` for the rest.

:::caution
`destroy` deletes the database, bucket, and volumes. Back up first. On GCP, the
bucket needs `bucket_force_destroy: true` or must be emptied first.
:::

## Doctor

`doctor` checks:

- binaries (`terraform`, `helm`, `kubectl`, cloud CLIs);
- the `gke-gcloud-auth-plugin` plugin on GCP;
- credentials loaded from `.secrets/<target>.env` or the shell;
- kubeconfig and cluster access;
- environment files and permissions.

Run it before `plan`; it fails early with an actionable message.

## Next steps

- [Per-cloud credentials](/provisioning/credentials/)
- [Per-cloud verification](/provisioning/verification/)
