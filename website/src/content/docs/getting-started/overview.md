---
title: Visão geral
description: O que é o OpenOju, o que está implementado e como as peças se encaixam.
---

O **OpenOju** é uma plataforma self-hosted e open-source para receber vídeos de
câmeras de segurança, detectar movimentação de forma assíncrona e revisar os
eventos em uma UI. A aplicação é multi-organização e foi desenhada para operar
com dados sensíveis: sessão opaca, isolamento por organização, audit logs,
retenção configurável e fluxos de LGPD/Marco Civil.

> **Sobre o nome** — *Ojú* é uma palavra iorubá para “olhos” ou “face”. O nome é
> uma referência cultural à ideia de observação atenta, não uma referência a
> orixás ou a práticas religiosas.

## O que você recebe

### Catálogo e análise

- Upload multipart pela UI e upload em partes para arquivos grandes.
- Importação por caminho/pasta dentro do diretório de mídia, com deduplicação
  por SHA-256 **por organização**.
- Geração de proxy MP4 para playback no navegador.
- Análise de movimentação com OpenCV: MOG2 + diferença entre frames, máscaras
  por perfil de câmera, supressão de mudança global de luminosidade e agregação
  temporal com histerese.
- Fila de jobs em Postgres, worker dedicado e progresso em tempo real (SSE).
- Eventos com thumbnail no ponto médio, clipe curto, score e revisão
  (confirmar/descartar).
- Outbox transacional para `event.created`, `analysis.completed` e
  `analysis.failed`, com dispatcher de webhooks assinados.

### Identidade, tenancy e segurança

- Postgres com database e role dedicados.
- Sessão opaca com cookie `HttpOnly`, `Secure` e `SameSite=Lax`; CSRF
  double-submit.
- Senha com Argon2id.
- Setup inicial protegido por `OJU_SETUP_TOKEN`, com organização, owner, grupos
  padrão e perfil `Default`.
- Grupos de permissão locais: `Owner`, `Admin`, `Operator`, `Viewer` e grupos
  customizados. Claims do IdP **não** concedem permissão.
- API keys `oju_<prefix>_<secret>` com hash HMAC-SHA256, escopos, expiração e
  revogação.
- Todas as rotas de catálogo são escopadas por `/api/v1/orgs/{slug}` e recursos
  de outra organização respondem 404.
- Audit logs para ações administrativas e access logs para visualização,
  streaming, download e exclusão.

### Operação

- MinIO/S3 com multipart presigned e playback por URL assinada; backend nativo
  para Azure Blob.
- Dispatcher de webhooks com HMAC, retry/backoff e proteção SSRF.
- Maintenance com retenção de mídia, metadados, logs e sessões.
- Legal hold e DSR com formulário público por organização.
- Chart Helm endurecido, stacks Terraform para AWS/GCP/Azure/Magalu e wizard de
  provisionamento.
- Licença Apache-2.0 e templates de compliance em
  [Segurança e LGPD](/security/overview/).

## Como funciona

```text
navegador / API key
        │
        ▼
   API (FastAPI) ──► Postgres (catálogo, fila, outbox)
        │                    │
        │                    ▼
        │              worker (OpenCV)
        │                    │
        ▼                    ▼
  object storage ◄──── proxy, thumbnails, clipes
        │
        ▼
  UI Angular (vídeos, eventos, revisão, admin)
```

1. O vídeo entra por upload ou importação e é gravado no storage.
2. Um job é enfileirado no Postgres.
3. O worker baixa o vídeo, gera o proxy e roda a análise.
4. Eventos, thumbnails e clipes são persistidos; o progresso vai por SSE.
5. A UI permite revisar, confirmar ou descartar eventos; o dispatcher entrega
   webhooks.

## Requisitos

| Cenário | Requisitos |
|---|---|
| Avaliação local | Docker e Docker Compose; Python 3.12 para os scripts |
| Desenvolvimento | Python 3.12+, Node.js 24+, FFmpeg |
| Produção | Kubernetes, Postgres 16, object storage S3-compatível ou Azure Blob |

Não há dependência de GPU: VAAPI é opcional e tem fallback para CPU.

## Limites conhecidos

- Não há reconhecimento facial, biometria ou captura de áudio por padrão.
- SQLite existe apenas na suíte de testes; produção usa Postgres.
- O `docker-compose.yml` da raiz é ambiente de desenvolvimento: produção é
  Kubernetes.
- Criptografia em repouso da mídia (LUKS/SSE) é responsabilidade do deployer e
  está registrada como pendência no
  [RIPD](/security/ripd/).

## Próximos passos

- [Quickstart com Docker](/getting-started/quickstart/)
- [Setup inicial](/getting-started/initial-setup/)
- [Arquitetura](/reference/architecture/)
- [Provisionamento em Kubernetes](/provisioning/overview/)
