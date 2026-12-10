---
title: Webhooks
description: Event contract, HMAC signature, and retry policy.
---

Webhooks are configured per organization and delivered by the dispatcher from the
transactional outbox. Delivery is **at-least-once**: the same event may arrive
more than once; use `id` and `X-Camera-Delivery` to deduplicate.

## Events

| Type | When |
|---|---|
| `event.created` | a motion event is detected |
| `analysis.completed` | video analysis has finished |
| `analysis.failed` | analysis failed |

Each endpoint can subscribe to all events or to a specific list. An empty list is
equivalent to `*`.

## Envelope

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

`analysis.completed` carries `video_id`, `job_id`, and `event_count`.
`analysis.failed` carries `video_id`, `job_id`, and `error`.

## Headers

| Header | Content |
|---|---|
| `Content-Type` | `application/json` |
| `User-Agent` | `CameraAnomaly-Webhook/1.0` |
| `X-Camera-Event` | event type |
| `X-Camera-Delivery` | delivery attempt id |
| `X-Camera-Timestamp` | Unix timestamp (seconds) |
| `X-Camera-Signature` | `sha256=<hex>` |

:::note
The headers keep the `X-Camera-` prefix for compatibility with existing
integrations, even after the rebrand to OpenOju.
:::

## Validating the signature

The signature is `HMAC-SHA256(secret, "<timestamp>.<body>")`:

```python
import hashlib, hmac

def valid(secret: str, timestamp: str, body: bytes, header: str) -> bool:
    message = f"{timestamp}.".encode() + body
    expected = "sha256=" + hmac.new(
        secret.encode(), message, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, header)
```

Reject very old timestamps (for example, more than 5 minutes) to reduce replay.
The secret is shown only once when the endpoint is created and is stored encrypted
with `OJU_FERNET_KEY`.

## Retries

| Attempt | Interval |
|---|---|
| 1 | immediate |
| 2 | 60 s |
| 3 | 5 min |
| 4 | 30 min |
| 5 | 2 h |
| 6 | 6 h |

`2xx` responses mark the delivery as successful. `4xx` (except `429`) and `5xx`
enter the retry policy; after `OJU_WEBHOOK_MAX_ATTEMPTS` the delivery is marked as
failed and appears in the endpoint history.

## SSRF protection

Before each delivery, the dispatcher validates the URL:

- only `https` (unless `OJU_WEBHOOK_ALLOW_HTTP=true`);
- no credentials embedded in the URL;
- blocking of `localhost`, `.local`, `.internal`, metadata endpoints, and private,
  loopback, link-local, multicast, and reserved IPs;
- DNS resolution checked before connecting.

## Diagnostics

The delivery history shows status, attempt, response, and error. Deliveries are
retained for `OJU_RETENTION_WEBHOOK_DAYS` (30 days).

## Next steps

- [HTTP API](/reference/api/)
- [Administration](/user-guide/administration/)
