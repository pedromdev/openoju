---
title: Webhook
description: 事件契约、HMAC 签名和重试策略。
---

Webhook 按组织配置，由 Dispatcher 从事务性 Outbox 投递。投递语义为
**at-least-once**：同一事件可能到达多次；请使用 `id` 和 `X-Camera-Delivery`
去重。

## 事件

| 类型 | 触发时机 |
|---|---|
| `event.created` | 检测到移动事件 |
| `analysis.completed` | 视频分析完成 |
| `analysis.failed` | 分析失败 |

每个端点可以订阅所有事件或特定列表。空列表等同于 `*`。

## 信封

```json
{
  "type": "event.created",
  "id": "outbox-event-id",
  "created_at": "2026-11-15T12:00:00+00:00",
  "data": {
    "id": "event-id",
    "video_id": "video-id",
    "start_s": 58.0,
    "end_s": 72.0,
    "score": 0.81,
    "review_status": "pending"
  }
}
```

`analysis.completed` 包含 `video_id`、`job_id` 和 `event_count`。
`analysis.failed` 包含 `video_id`、`job_id` 和 `error`。

## 请求头

| 请求头 | 内容 |
|---|---|
| `Content-Type` | `application/json` |
| `User-Agent` | `CameraAnomaly-Webhook/1.0` |
| `X-Camera-Event` | 事件类型 |
| `X-Camera-Delivery` | 投递尝试 ID |
| `X-Camera-Timestamp` | Unix 时间戳（秒） |
| `X-Camera-Signature` | `sha256=<hex>` |

:::note
为兼容现有集成，即使已更名为 OpenOju，这些请求头仍保留 `X-Camera-` 前缀。
:::

## 验证签名

签名计算方式为 `HMAC-SHA256(secret, "<timestamp>.<body>")`：

```python
import hashlib, hmac

def valid(secret: str, timestamp: str, body: bytes, header: str) -> bool:
    message = f"{timestamp}.".encode() + body
    expected = "sha256=" + hmac.new(
        secret.encode(), message, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, header)
```

请拒绝过于陈旧的时间戳（例如超过 5 分钟），以减少重放攻击。密钥仅在创建
端点时显示一次，并使用 `OJU_FERNET_KEY` 加密存储。

## 重试

| 尝试 | 间隔 |
|---|---|
| 1 | 立即 |
| 2 | 60 秒 |
| 3 | 5 分钟 |
| 4 | 30 分钟 |
| 5 | 2 小时 |
| 6 | 6 小时 |

`2xx` 响应会将投递标记为成功。`4xx`（`429` 除外）和 `5xx` 会进入重试策略；
超过 `OJU_WEBHOOK_MAX_ATTEMPTS` 后，投递会被标记为失败并显示在端点历史中。

## SSRF 防护

每次投递前，Dispatcher 会校验 URL：

- 仅允许 `https`（除非 `OJU_WEBHOOK_ALLOW_HTTP=true`）；
- URL 中不得嵌入凭据；
- 阻止 `localhost`、`.local`、`.internal`、元数据端点以及私有 IP、回环、
  link-local、多播和保留地址；
- 连接前检查 DNS 解析结果。

## 诊断

投递历史显示状态、尝试次数、响应和错误。投递记录保留
`OJU_RETENTION_WEBHOOK_DAYS`（30 天）。

## 下一步

- [HTTP API](/reference/api/)
- [管理](/user-guide/administration/)
