---
title: 安全概述
description: 会话、租户、API key、审计和响应头控制。
---

OpenOju 专为处理敏感数据而设计。本页概述已实现的管控措施；操作细节见
[管理](/user-guide/administration/)。

## 认证

| 机制 | 详情 |
|---|---|
| 会话 | 不透明 Cookie `HttpOnly`、`Secure`、`SameSite=Lax` |
| CSRF | 双重提交（`openoju_csrf` + `X-CSRF-Token` 请求头） |
| 密码 | Argon2id |
| SSO | OIDC，支持时使用 state 和 PKCE |
| API key | `oju_<prefix>_<secret>`，HMAC-SHA256 哈希，作用域和过期 |
| Break-glass | 所有者的本地登录保持可用 |

## 租户隔离

- 所有目录路由都限定在 `/api/v1/orgs/{slug}` 下。
- 其他组织的资源返回 **404** 而非 403，以免泄露其存在。
- API key 的组织由凭据隐式确定；请求体中的 `organization_id` 会被忽略。
- 跨租户隔离测试已纳入测试套件。

## 授权

- 权限通过本地权限组授予。
- IdP 的 Claims 不会授予权限。
- 除非明确授予，否则权限默认拒绝。
- 系统权限组：`Owner`、`Admin`、`Operator`、`Viewer`；自定义权限组可组合
  细粒度权限。

## 审计

| 日志 | 内容 | 保留 |
|---|---|---|
| 审计日志 | 管理操作、操作者、资源、IP、元数据 | 12 个月 |
| 访问日志 | 查看、流式播放、下载、导出、删除 | 6 个月 |

日志不会存储视频内容或不必要的敏感数据。

## 网络与应用防护

- 安全响应头（HSTS、`X-Content-Type-Options`、`X-Frame-Options`、
  `Referrer-Policy`）。
- 登录速率限制（`OJU_LOGIN_RATE_LIMIT_*`），多副本时使用 Postgres 后端。
- Webhook 使用 HMAC、重试/退避和 SSRF 防护（阻止私有 IP、回环和元数据
  端点）。
- Webhook 和 IdP 密钥使用 `OJU_FERNET_KEY` 静态加密。
- 上传按大小和类型校验；导入路径限制在媒体根目录内。

## 部署方职责

- TLS 和 DNS。
- 静态加密（LUKS/SSE）——已在 RIPD 中记录为待办事项。
- 备份和恢复测试。
- 轮换 `OJU_SECRET_KEY`、`OJU_FERNET_KEY`、API 密钥和云凭据。
- 定期审查权限组和访问权限。

## 参考

- [LGPD 检查清单](/security/lgpd-checklist/)
- [《巴西互联网公民权利框架》](/security/marco-civil/)
- [保留](/security/retention/)
- [事件响应](/security/incident-response/)

## 下一步

- [管理](/user-guide/administration/)
- [环境变量参考](/reference/environment/)
