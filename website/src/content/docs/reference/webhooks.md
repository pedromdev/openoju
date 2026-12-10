---
title: Webhooks
description: Contrato de eventos, assinatura HMAC e política de retentativa.
---

Webhooks são configurados por organização e entregues pelo dispatcher a partir
do outbox transacional. A entrega é **at-least-once**: o mesmo evento pode
chegar mais de uma vez; use `id` e `X-Camera-Delivery` para deduplicar.

## Eventos

| Tipo | Quando |
|---|---|
| `event.created` | um evento de movimentação é detectado |
| `analysis.completed` | a análise do vídeo terminou |
| `analysis.failed` | a análise falhou |

Cada endpoint pode assinar todos os eventos ou uma lista específica. Lista vazia
equivale a `*`.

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

`analysis.completed` traz `video_id`, `job_id` e `event_count`.
`analysis.failed` traz `video_id`, `job_id` e `error`.

## Headers

| Header | Conteúdo |
|---|---|
| `Content-Type` | `application/json` |
| `User-Agent` | `CameraAnomaly-Webhook/1.0` |
| `X-Camera-Event` | tipo do evento |
| `X-Camera-Delivery` | id da tentativa de entrega |
| `X-Camera-Timestamp` | Unix timestamp (segundos) |
| `X-Camera-Signature` | `sha256=<hex>` |

:::note
Os headers mantêm o prefixo `X-Camera-` por compatibilidade com integrações
existentes, mesmo após o rebranding para OpenOju.
:::

## Validar a assinatura

A assinatura é `HMAC-SHA256(secret, "<timestamp>.<body>")`:

```python
import hashlib, hmac

def valid(secret: str, timestamp: str, body: bytes, header: str) -> bool:
    message = f"{timestamp}.".encode() + body
    expected = "sha256=" + hmac.new(
        secret.encode(), message, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, header)
```

Rejeite timestamps muito antigos (por exemplo, mais de 5 minutos) para reduzir
replay. O segredo é exibido uma única vez na criação do endpoint e fica
criptografado com `OJU_FERNET_KEY`.

## Retentativas

| Tentativa | Intervalo |
|---|---|
| 1 | imediata |
| 2 | 60 s |
| 3 | 5 min |
| 4 | 30 min |
| 5 | 2 h |
| 6 | 6 h |

Respostas `2xx` marcam a entrega como sucesso. `4xx` (exceto `429`) e `5xx`
entram na política de retry; após `OJU_WEBHOOK_MAX_ATTEMPTS` a entrega fica
como falha e aparece no histórico do endpoint.

## Proteção SSRF

Antes de cada entrega o dispatcher valida a URL:

- apenas `https` (salvo `OJU_WEBHOOK_ALLOW_HTTP=true`);
- sem credenciais embutidas na URL;
- bloqueio de `localhost`, `.local`, `.internal`, metadata endpoints e IPs
  privados, loopback, link-local, multicast e reservados;
- resolução DNS conferida antes da conexão.

## Diagnóstico

O histórico de entregas mostra status, tentativa, resposta e erro. Entregas são
retidas por `OJU_RETENTION_WEBHOOK_DAYS` (30 dias).

## Próximos passos

- [API HTTP](/reference/api/)
- [Administração](/user-guide/administration/)
