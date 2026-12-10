---
title: 隐私与 DSR
description: 配置保留、法律保留和数据主体请求处理。
---

OpenOju 将隐私视为运维工作，而非 FAQ：保留策略可配置，法律保留可暂停数据
丢弃，每个组织都有用于数据主体请求（DSR）的公开表单。

## 保留

| 数据 | 默认值 | 变量 |
|---|---:|---|
| 媒体（原始文件、代理、片段、缩略图） | 30 天 | `OJU_RETENTION_MEDIA_DAYS` |
| 事件元数据 | 12 个月 | 组织策略 |
| 访问日志 | 6 个月 | `OJU_RETENTION_ACCESS_LOG_MONTHS` |
| 审计日志 | 12 个月 | `OJU_RETENTION_AUDIT_MONTHS` |
| 会话 | 30 天 | `OJU_RETENTION_SESSION_DAYS` |
| Webhook 投递 | 30 天 | `OJU_RETENTION_WEBHOOK_DAYS` |
| 邀请 | 7 天 | 固定 |
| 未完成的上传 | 48 小时 | 固定 |

维护任务每隔 `OJU_MAINTENANCE_INTERVAL_S`（1 小时）运行一次，并按类型记录
删除数量。失败会触发运维告警。

:::caution
《巴西互联网公民权利框架》要求访问日志至少保留 6 个月。请勿将
`OJU_RETENTION_ACCESS_LOG_MONTHS` 设置为更小的值。
:::

## 法律保留

法律保留会暂停视频及相关事件的丢弃，不受保留策略影响。用于：

- 内部调查；
- 法院命令；
- 审计或取证；
- 安全事件。

法律保留会在审计日志中记录授权人、日期和理由。保留生效期间，手动删除也会被
阻止。

## DSR — 数据主体请求

每个组织都有一个公开页面：

```text
https://openoju.example.com/privacy/{slug}
```

页面展示当前生效的隐私政策和请求表单。推荐流程：

1. 数据主体描述请求并提供联系方式。
2. 组织通过独立渠道验证身份。
3. 拥有 `data_subject_requests.manage` 权限的团队定位相关数据。
4. 在 15 天内记录并发送回复。
5. 导出和删除操作都会记录在审计日志中。

:::note
OpenOju 界面目前仅提供葡萄牙语版本。本页截图显示的是葡萄牙语界面。
:::

![公开的隐私页面和 DSR 表单](/screens/privacy-public.png)

*按组织划分的公开页面，包含政策和请求表单。*

## 导出与删除

- 导出必须排除与请求无关的第三方数据。
- 除法律义务或法律保留外，删除会移除媒体和元数据。
- 其他组织的数据绝不会出现在结果中：跨租户隔离会返回 404。
- 丢弃操作会记录，但不包含个人内容。

## 组织设置

隐私页面允许编辑：

- 政策和摄像头告知文本；
- 数据保护官（DPO）联系方式；
- 允许的保留期限；
- 政策的已发布版本。

修改需要 `privacy.manage` 权限，并会被审计。

## 参考文档

- [LGPD 检查清单](/security/lgpd-checklist/)
- [ROPA](/security/ropa/)
- [RIPD](/security/ripd/)
- [保留策略](/security/retention/)
- [事件响应](/security/incident-response/)

## 下一步

- [管理](/user-guide/administration/)
- [隐私模板](/security/templates/)
