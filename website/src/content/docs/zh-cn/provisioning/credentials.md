---
title: 各云平台凭据
description: 使用官方 CLI 进行认证，不将密钥写入仓库。
---

向导使用**官方 CLI** 进行认证。密钥绝不会写入 `answers.yaml`。

## 快速方式

```bash
./scripts/cloud-setup.sh --cloud aws      # azure | gcp | magalu
eval "$(./scripts/cloud-env.sh aws)"      # exporta no shell atual (opcional)
./scripts/cloud-setup.sh --check          # permissões + login
```

这些值保存在 `.secrets/<nuvem>.env` 中，目录权限为 `700`，文件权限为 `600`。
该目录被 Git 忽略。`provision.py` 会根据环境目标自动加载该文件。

禁用自动加载：

```bash
python3 scripts/provision.py apply --env prod --no-credentials
```

## 各目标的变量

| 目标 | 变量 |
|---|---|
| AWS | `AWS_PROFILE`（SSO）或 `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` |
| GCP | `GOOGLE_APPLICATION_CREDENTIALS` 和 `TF_VAR_project_id` |
| Azure | `ARM_CLIENT_ID`、`ARM_CLIENT_SECRET`、`ARM_TENANT_ID`、`ARM_SUBSCRIPTION_ID` |
| Magalu | `TF_VAR_mgc_api_key` 和 `TF_VAR_mgc_key_pair_id`/`TF_VAR_mgc_key_pair_secret` |

## 最低权限范围

| 云平台 | 权限 |
|---|---|
| AWS | VPC、EKS、RDS、S3、IAM、ELB、ECR |
| GCP | GKE、Cloud SQL、Storage、IAM、Artifact Registry |
| Azure | 订阅的 Contributor、ACR、AKS |
| Magalu | MKE、DBaaS、Object Storage、网络；如需发布镜像，还需要 Container Registry [Write] |

## 最佳实践

1. 尽可能使用 SSO 或临时凭据。
2. 切勿将密钥粘贴到 issue、PR 或聊天中。
3. 验证后轮换凭据。
4. 运行时优先使用资源级作用域的角色（IRSA/Workload Identity）。
5. 在 `plan` 之前使用 `./scripts/cloud-setup.sh --check` 检查。

## CI

CI **绝不**接收云凭据。任务使用 SQLite、Azurite 和 `kind`。如果某个工作流
引用了 `AWS_*`、`ARM_*`、`GOOGLE_*` 或 `TF_VAR_mgc_*`，防护测试会失败。

## 下一步

- [向导](/provisioning/wizard/)
- [按云平台验证](/provisioning/verification/)
