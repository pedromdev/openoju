---
title: 管理
description: 管理成员、权限组、API key、SSO 和审计日志。
---

**管理**区域汇集组织的身份、访问控制和审计记录。

:::note
OpenOju 界面目前仅提供葡萄牙语版本。本页截图显示的是葡萄牙语界面。
:::

![包含成员和权限组的管理页面](/screens/administration.png)

*管理：组织的成员、权限组和权限。*

## 成员与邀请

成员通过邀请或 OIDC 自动配置加入。权限：

| 操作 | 权限 |
|---|---|
| 查看成员 | `members.view` |
| 邀请 | `members.invite` |
| 编辑/移除 | `members.manage` |

邀请 7 天后过期，并记录在审计日志中。最后一位所有者不能被移除。

## 权限组与权限

权限组是组织本地的。IdP 的 Claims 不会授予权限：用户与权限组之间的关联是
显式的。

| 权限组 | 权限 |
|---|---|
| `Owner` | 全部权限，包括移除管理员 |
| `Admin` | 全部权限，但不能移除最后一位所有者 |
| `Operator` | 上传、分析、复核、删除和配置管理 |
| `Viewer` | 读取视频、事件、配置和任务 |

可用权限：

```text
organization.view      organization.manage
members.view           members.invite          members.manage
groups.manage
videos.view            videos.upload           videos.manage
videos.analyze         events.view             events.review
profiles.view          profiles.manage         jobs.view
jobs.cancel            api_keys.manage         webhooks.manage
audit.view             privacy.manage          data_subject_requests.manage
```

自定义权限组可以实现例如：一个仅拥有 `events.review` 而没有 `videos.manage`
的 `Revisor`，或一个只有 `audit.view` 的 `Auditor`。

## API keys

API key 用于认证机器和接入流水线：

```text
oju_<prefix>_<secret>
```

- 密钥使用 HMAC-SHA256 存储，绝不明文保存；
- 组织由凭据隐式确定；
- 可用作用域：`ingest:write`、`videos:read`、`events:read`、
  `profiles:read`；
- 运维中必须设置过期和吊销；
- 请求体中的 `organization_id` 会被忽略。

![作用域为 ingest:write 的 API key 标签页](/screens/administration-api-keys.png)

*API key 标签页：名称、作用域和吊销。*

接入示例：

```bash
curl -X POST https://openoju.example.com/api/v1/ingest/uploads \
  -H "Authorization: Bearer $OJU_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"filename":"portaria.mp4","size":12345678}'
```

请定期轮换密钥，并立即吊销任何泄露的凭据。

## SSO OIDC

```bash
OJU_OIDC_ENABLED=true
OJU_OIDC_ISSUER=https://idp.example.com/realms/openoju
OJU_OIDC_CLIENT_ID=openoju
OJU_OIDC_CLIENT_SECRET=...
OJU_OIDC_REDIRECT_URI=https://openoju.example.com/api/v1/auth/oidc/callback
OJU_OIDC_SCOPES="openid email profile"
OJU_OIDC_AUTO_PROVISION=false
OJU_OIDC_DEFAULT_GROUP=Viewer
```

当 `AUTO_PROVISION=true` 时，首次登录会在默认权限组中创建用户。否则，用户必须
先被邀请。所有者的本地登录仍可作为应急访问方式。

:::caution
不要将 IdP 的角色直接映射为权限。OpenOju 有意忽略授权 Claims：唯一可信来源是
本地权限组。
:::

## 日志

| 日志 | 内容 | 默认保留 |
|---|---|---|
| 审计日志 | 管理操作，包含操作者、资源、IP 和元数据 | 12 个月 |
| 访问日志 | 查看、流式播放、下载、导出和删除 | 6 个月 |

审计日志用于调查和数据主体请求。访问日志满足《巴西互联网公民权利框架》的
日志留存要求。参见
[《巴西互联网公民权利框架》](/security/marco-civil/)。

## Webhook

Webhook 端点按组织管理，需要 `webhooks.manage` 权限。每个端点拥有自己的密钥
（使用 `OJU_FERNET_KEY` 加密）、事件列表和投递历史。契约见
[Webhook](/reference/webhooks/)。

## 下一步

- [隐私与 DSR](/user-guide/privacy/)
- [安全](/security/overview/)
- [环境变量](/reference/environment/)
