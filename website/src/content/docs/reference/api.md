---
title: API HTTP
description: Autenticação, escopo por organização e principais rotas.
---

A API é FastAPI e expõe OpenAPI em:

| Recurso | URL |
|---|---|
| Swagger UI | `/docs` |
| ReDoc | `/redoc` |
| OpenAPI JSON | `/openapi.json` |

Com o SPA publicado, essas rotas continuam servidas pela API (o fallback do
Angular as exclui de propósito).

## Autenticação

### Sessão

Requisições de navegador usam o cookie `openoju_session`. Métodos que alteram
estado exigem o header `X-CSRF-Token` com o valor do cookie `openoju_csrf`
(double-submit).

### API key

Rotas de máquina usam:

```http
Authorization: Bearer oju_<prefix>_<secret>
```

A organização é implícita na credencial. `organization_id` no corpo é ignorado.
Escopos: `ingest:write`, `videos:read`, `events:read`, `profiles:read`.

## Escopo por organização

Todas as rotas de catálogo vivem em:

```text
/api/v1/orgs/{slug}/...
```

Recursos de outra organização respondem **404**. O isolamento é validado por
testes e não depende do frontend.

## Rotas principais

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | saúde e espaço em disco |
| GET | `/api/v1/auth/setup/status` | setup pendente? |
| POST | `/api/v1/auth/setup` | setup inicial com token |
| POST | `/api/v1/auth/login` | login local |
| POST | `/api/v1/auth/logout` | revoga a sessão |
| POST | `/api/v1/auth/logout-all` | revoga todas as sessões |
| GET | `/api/v1/auth/me` | usuário, org ativa e permissões |
| POST | `/api/v1/auth/switch-organization` | troca a org ativa |
| GET | `/api/v1/organizations` | organizações do usuário |
| GET | `/api/v1/orgs/{slug}/videos` | catálogo |
| POST | `/api/v1/orgs/{slug}/videos/upload` | upload multipart |
| POST | `/api/v1/orgs/{slug}/uploads/init` | inicia upload em partes |
| PUT | `/api/v1/orgs/{slug}/uploads/{id}/parts/{n}` | envia uma parte |
| POST | `/api/v1/orgs/{slug}/uploads/{id}/complete` | conclui o upload |
| POST | `/api/v1/orgs/{slug}/videos/import` | importar por caminho |
| DELETE | `/api/v1/orgs/{slug}/videos/{id}` | excluir vídeo e mídia |
| POST | `/api/v1/orgs/{slug}/videos/bulk-delete` | exclusão em lote |
| POST | `/api/v1/orgs/{slug}/videos/{id}/analyze` | reenfileirar |
| GET | `/api/v1/orgs/{slug}/videos/{id}/stream` | proxy com `Range` |
| GET | `/api/v1/orgs/{slug}/jobs/{id}/events` | SSE de progresso |
| PATCH | `/api/v1/orgs/{slug}/events/{id}` | revisão |
| GET/POST/PUT/DELETE | `/api/v1/orgs/{slug}/profiles` | perfis de câmera |
| GET/POST | `/api/v1/orgs/{slug}/members` | membros e convites |
| GET/POST/PUT | `/api/v1/orgs/{slug}/groups` | grupos e permissões |
| GET/POST/DELETE | `/api/v1/orgs/{slug}/api-keys` | API keys |
| GET | `/api/v1/orgs/{slug}/audit` | audit log |
| POST | `/api/v1/ingest/uploads` | upload por API key |
| POST | `/api/v1/ingest/batches` | lote de ingestão |

## Erros

| Status | Significado |
|---|---|
| `400` | payload inválido |
| `401` | sem sessão ou credencial inválida |
| `403` | permissão ausente |
| `404` | recurso inexistente **ou de outra organização** |
| `409` | conflito de estado (ex.: nome duplicado) |
| `413` | upload acima do limite |
| `429` | rate limit de login |

Erros seguem o formato padrão do FastAPI (`detail`), com mensagens em português
quando a origem é a aplicação.

## Ingestão por máquina

```bash
# 1. inicia o upload
curl -X POST https://openoju.example.com/api/v1/ingest/uploads \
  -H "Authorization: Bearer $OJU_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"filename":"portaria.mp4","size":12345678}'

# 2. envia as partes nas URLs retornadas e conclui
curl -X POST https://openoju.example.com/api/v1/ingest/uploads/$ID/complete \
  -H "Authorization: Bearer $OJU_API_KEY"
```

A deduplicação por SHA-256 continua valendo: reenviar o mesmo arquivo devolve o
vídeo e o job existentes.

## Versionamento

- Rotas sob `/api/v1`.
- Mudanças incompatíveis exigem nova major.
- Mudanças de variável de ambiente são registradas no
  [changelog](/project/changelog/).

## Próximos passos

- [Webhooks](/reference/webhooks/)
- [Arquitetura](/reference/architecture/)
