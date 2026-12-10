---
title: 初始设置
description: 使用一次性令牌创建组织、所有者及默认权限组。
---

初始设置是应用唯一允许在无会话状态下创建组织的时机。它由 `OJU_SETUP_TOKEN`
保护，这是一个在环境中定义的一次性令牌。

## 开始之前

- 已定义 `OJU_SETUP_TOKEN`（生产环境中至少 32 个随机字符）。
- `OJU_PUBLIC_BASE_URL` 指向真实的公开 URL。
- 已配置 TLS：会话 Cookie 默认使用 `Secure`
  （`OJU_COOKIE_SECURE=true`）。

:::caution
切勿重复使用已使用过的设置令牌。如需重新创建安装，请生成新令牌并重启 API。
:::

## 通过 UI

访问 `/setup` 并填写：

| 字段 | 说明 |
|---|---|
| 令牌 | `OJU_SETUP_TOKEN` 的值 |
| 组织 | 显示名称，例如 `Acme Security` |
| Slug | URL 标识符，例如 `acme` |
| 所有者 | 第一位管理员的电子邮件、密码和姓名 |

完成后，所有者的会话会自动创建。

## 通过 API

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/setup \
  -H 'Content-Type: application/json' \
  -d '{
    "token": "'"$OJU_SETUP_TOKEN"'",
    "organization_name": "Acme Security",
    "organization_slug": "acme",
    "owner_email": "owner@acme.example",
    "owner_password": "uma-senha-longa-e-unica",
    "owner_display_name": "Owner Acme"
  }'
```

返回 `201`，包含创建的组织和用户。

## 创建的内容

- 组织和逻辑数据库；
- 使用 Argon2id 密码的所有者用户；
- 系统权限组：`Owner`、`Admin`、`Operator`、`Viewer`；
- `Default` 摄像头配置；
- 默认隐私和保留设置。

## 权限组与权限

权限通过本地权限组授予。IdP 的 Claims 不会授予访问权限。

| 权限组 | 摘要 |
|---|---|
| `Owner` | 完全控制；不可被移除。 |
| `Admin` | 完整管理权限，但不能移除最后一位所有者。 |
| `Operator` | 上传、分析、复核、删除和配置管理。 |
| `Viewer` | 只读。 |

自定义权限组可以组合细粒度权限，例如 `videos.manage`、`events.review`、
`api_keys.manage` 和 `audit.view`。完整列表见
[管理](/user-guide/administration/)。

## 初始任务

1. 创建一个[摄像头配置](/user-guide/camera-profiles/)，包含场景所需的掩码。
2. 邀请成员并分配权限组。
3. 创建一个 [API key](/user-guide/administration/#api-keys)，用于机器接入。
4. 检查[隐私设置](/user-guide/privacy/)和保留策略。
5. 如需使用 SSO，请配置 [OIDC](/user-guide/administration/#sso-oidc)。

## 应急访问（Break-glass）

如果 IdP 不可用，所有者的本地登录仍然有效。所有者可以创建另一个属于
`Owner` 权限组的本地用户，并使用该访问权限恢复运维。之后请吊销临时访问权限。

## 故障排查

| 症状 | 可能原因 |
|---|---|
| `setup_required: false` | 设置已完成；请使用常规登录。 |
| `401 invalid setup token` | 令牌错误或已被使用。 |
| `400 slug inválido` | 请使用小写字母、数字和连字符。 |
| 重定向到 `/login` | 组织已存在。 |
