---
title: Arquitetura
description: Componentes, fila de jobs, outbox e limites de confiança.
---

## Componentes

```text
┌──────────────┐      ┌─────────────────────┐
│  navegador   │─────▶│ API (FastAPI)       │
│  / API key   │      │  ├─ SPA Angular     │
└──────────────┘      │  ├─ sessão + CSRF   │
                      │  └─ SSE de progresso│
                      └───────┬─────────────┘
                              │
              ┌───────────────┼────────────────┐
              ▼               ▼                ▼
       ┌────────────┐  ┌────────────┐  ┌──────────────┐
       │ Postgres   │  │ object     │  │ worker       │
       │ catálogo,  │  │ storage    │  │ (OpenCV)     │
       │ fila,      │  │ mídia,     │  └──────┬───────┘
       │ outbox     │  │ logs       │         │
       └─────┬──────┘  └────────────┘         │
             │                               │
             ▼                               ▼
       ┌────────────┐                  ┌────────────┐
       │ dispatcher │                  │maintenance │
       │ webhooks   │                  │ retenção   │
       └────────────┘                  └────────────┘
```

| Componente | Responsabilidade |
|---|---|
| API | autenticação, CRUD, upload, SSE, playback, estáticos |
| Worker | análise, proxy, thumbnails, clipes, logs de job |
| Dispatcher | fan-out do outbox e entrega de webhooks |
| Maintenance | retenção de mídia, metadados, logs e sessões |
| Postgres | catálogo, fila (`SKIP LOCKED`), outbox, auditoria |
| Object storage | mídia, artefatos e logs de job |

## Fluxo de uma análise

1. API valida e grava o vídeo; calcula SHA-256 e deduplica por organização.
2. Um job é inserido na fila do Postgres.
3. Worker reserva o job com `SELECT ... FOR UPDATE SKIP LOCKED`.
4. Baixa o vídeo (ou usa o arquivo local), gera o proxy MP4 e amostra frames.
5. Aplica máscaras, MOG2, diferença entre frames e filtro de luminosidade.
6. Agrega eventos, grava thumbnails/clipes e atualiza o vídeo.
7. Emite `event.created` e `analysis.completed` no outbox, na mesma transação.
8. Dispatcher entrega webhooks com HMAC e backoff.
9. API serve o resultado; o frontend recebe progresso por SSE.

## Por que outbox

Gravar o evento de domínio e o registro de outbox na mesma transação garante
**at-least-once** sem perder eventos quando o dispatcher cai. Consumidores devem
deduplicar por `id`/`X-Camera-Delivery`.

## Por que `SKIP LOCKED`

Permite múltiplos workers sem broker externo e sem job duplicado. A fila vive no
Postgres, junto com o catálogo — menos um componente para operar.

## Storage

- `local`: API e worker precisam de volume compartilhado.
- `s3`: uploads direto no bucket, presign e logs de job no object storage.
- `azure`: staged blocks e SAS; Workload Identity no AKS.

Sem RWX, use `media.mode=emptyDir` e storage remoto. O log do job é publicado no
bucket para ser lido por qualquer réplica.

## Limites de confiança

| Fronteira | Controle |
|---|---|
| Internet → API | TLS, rate limit, sessão/CSRF ou API key |
| API → Postgres | role dedicada, queries escopadas por org |
| API/worker → storage | credenciais de curta duração ou role de workload |
| Organização A → B | escopo por slug, 404 cross-tenant, testes |
| Webhook → destino | HMAC, SSRF guard, HTTPS |
| Operador → dados | grupos locais, audit/access logs |

## Decisões

- Migrations em Job de hook, não no start da API.
- SQLite só em testes; produção usa Postgres.
- Claims do IdP não concedem permissão.
- Eventos de webhook mantêm headers `X-Camera-*` por compatibilidade.

## Próximos passos

- [API HTTP](/reference/api/)
- [Segurança](/security/overview/)
