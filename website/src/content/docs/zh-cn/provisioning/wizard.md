---
title: 部署配置向导
description: 使用 init、doctor、plan、apply 和 destroy 创建环境。
---

`scripts/provision.py` 仅使用标准库：可直接用 `python3` 运行，无需 venv。

## 命令

| 命令 | 功能 |
|---|---|
| `init` | 询问并生成环境 |
| `doctor` | 检查可执行文件、kubeconfig、凭据和文件 |
| `render` | 根据 `answers.yaml` 重新生成 `values.yaml` |
| `plan` | `terraform plan` + `helm template`（写入 `render.yaml`） |
| `apply` | Terraform → Secret → `helm upgrade` → rollout → `helm test` |
| `destroy` | `helm uninstall` + `terraform destroy`（需要输入名称确认） |

## 参数

```text
--env/-e NOME        ambiente (default: dev)
--target             local|onprem|aws|azure|gcp|magalu
--answers ARQUIVO    respostas prontas (modo não interativo)
--yes/-y             aceita todos os defaults
--force              sobrescreve ambiente existente
--verbose/-v         mais saída
--no-credentials     não carrega .secrets/<alvo>.env
```

## 推荐流程

```bash
python3 scripts/provision.py init  --env prod --target aws
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
python3 scripts/provision.py apply  --env prod
```

`plan` 会写入 `render.yaml`，包含 Helm 清单和 Terraform 计划。请在 `apply`
之前检查。

## 非交互模式

```bash
cp deploy/environments/prod/answers.yaml /tmp/answers.yaml
python3 scripts/provision.py init --env prod --answers /tmp/answers.yaml --yes
```

`answers.yaml` 从不包含密钥；`secrets.env` 从不纳入版本控制。

## 幂等性

- `init` 和 `render` 会保留已有密钥：仅生成缺失的键。
- `apply` 使用 `kubectl apply` 重新应用 Secret；要轮换密钥，请编辑
  `secrets.env` 并运行 `apply`。
- `outputs.json` 保存只有 Terraform 知道的值（存储桶、端点、IRSA/Workload
  Identity 注解）。`render` 会重新应用该文件，因此重新生成 values 不会丢失
  真实的存储桶。

## Destroy

`destroy` 要求输入环境名称以确认。它可以容忍集群已被移除：如果
`helm uninstall` 无法访问 API server，会给出提示并继续执行其余部分的
`terraform destroy`。

:::caution
`destroy` 会删除数据库、存储桶和卷。请提前备份。在 GCP 中，存储桶需要设置
`bucket_force_destroy: true` 或提前清空。
:::

## Doctor

`doctor` 会检查：

- 可执行文件（`terraform`、`helm`、`kubectl`、云 CLI）；
- GCP 上的 `gke-gcloud-auth-plugin` 插件；
- 从 `.secrets/<alvo>.env` 或 shell 加载的凭据；
- kubeconfig 和集群访问权限；
- 环境文件和权限。

请在 `plan` 之前运行；它会尽早失败并提供可操作的提示。

## 下一步

- [各云平台凭据](/provisioning/credentials/)
- [按云平台验证](/provisioning/verification/)
