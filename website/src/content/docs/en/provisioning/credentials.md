---
title: Per-cloud credentials
description: Authenticate the official CLIs without storing secrets in the repository.
---

The wizard uses the **official CLIs** to authenticate. Secrets never enter
`answers.yaml`.

## Quick path

```bash
./scripts/cloud-setup.sh --cloud aws      # azure | gcp | magalu
eval "$(./scripts/cloud-env.sh aws)"      # exporta no shell atual (opcional)
./scripts/cloud-setup.sh --check          # permissões + login
```

Values live in `.secrets/<cloud>.env`, with a `700` directory and `600` files. The
directory is Git-ignored. `provision.py` loads the file automatically based on the
environment target.

To disable auto-load:

```bash
python3 scripts/provision.py apply --env prod --no-credentials
```

## Variables per target

| Target | Variables |
|---|---|
| AWS | `AWS_PROFILE` (SSO) or `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` |
| GCP | `GOOGLE_APPLICATION_CREDENTIALS` and `TF_VAR_project_id` |
| Azure | `ARM_CLIENT_ID`, `ARM_CLIENT_SECRET`, `ARM_TENANT_ID`, `ARM_SUBSCRIPTION_ID` |
| Magalu | `TF_VAR_mgc_api_key` and `TF_VAR_mgc_key_pair_id`/`TF_VAR_mgc_key_pair_secret` |

## Minimum scopes

| Cloud | Permissions |
|---|---|
| AWS | VPC, EKS, RDS, S3, IAM, ELB, ECR |
| GCP | GKE, Cloud SQL, Storage, IAM, Artifact Registry |
| Azure | Contributor on the subscription, ACR, AKS |
| Magalu | MKE, DBaaS, Object Storage, network; Container Registry [Write] if publishing an image |

## Best practices

1. Use SSO or temporary credentials whenever possible.
2. Never paste keys into an issue, PR, or chat.
3. Rotate credentials after validation.
4. Prefer resource-scoped roles (IRSA/Workload Identity) at runtime.
5. Check with `./scripts/cloud-setup.sh --check` before `plan`.

## CI

CI **never** receives cloud credentials. Jobs use SQLite, Azurite, and `kind`. A
guard test fails if a workflow references `AWS_*`, `ARM_*`, `GOOGLE_*`, or
`TF_VAR_mgc_*`.

## Next steps

- [Wizard](/provisioning/wizard/)
- [Per-cloud verification](/provisioning/verification/)
