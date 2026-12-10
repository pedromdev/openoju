---
title: Visão geral de segurança
description: Controles de sessão, tenancy, API keys, auditoria e headers.
---

O OpenOju foi desenhado para operar dados sensíveis. Esta página resume os
controles implementados; os detalhes operacionais ficam em
[Administração](/user-guide/administration/).

## Autenticação

| Mecanismo | Detalhe |
|---|---|
| Sessão | cookie opaco `HttpOnly`, `Secure`, `SameSite=Lax` |
| CSRF | double-submit (`openoju_csrf` + header `X-CSRF-Token`) |
| Senha | Argon2id |
| SSO | OIDC com state e PKCE quando suportado |
| API key | `oju_<prefix>_<secret>`, hash HMAC-SHA256, escopos e expiração |
| Break-glass | login local do owner permanece disponível |

## Tenancy

- Todas as rotas de catálogo são escopadas por `/api/v1/orgs/{slug}`.
- Recursos de outra organização respondem **404**, não 403, para não revelar
  existência.
- A organização de uma API key é implícita na credencial; `organization_id` no
  corpo é ignorado.
- Testes de isolamento cross-tenant fazem parte da suíte.

## Autorização

- Permissões são concedidas por grupos locais.
- Claims do IdP não concedem permissão.
- Uma permissão é negada a menos que esteja explicitamente presente.
- Grupos do sistema: `Owner`, `Admin`, `Operator`, `Viewer`; grupos
  customizados combinam permissões granulares.

## Auditoria

| Log | Conteúdo | Retenção |
|---|---|---|
| Audit log | ações administrativas, ator, recurso, IP, metadados | 12 meses |
| Access log | view, stream, download, export, delete | 6 meses |

Os logs não armazenam conteúdo de vídeo nem dados sensíveis desnecessários.

## Proteções de rede e aplicação

- Headers de segurança (HSTS, `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`).
- Rate limit de login (`OJU_LOGIN_RATE_LIMIT_*`), com backend Postgres para
  múltiplas réplicas.
- Webhooks com HMAC, retry/backoff e proteção SSRF (bloqueio de IP privado,
  loopback e metadata endpoints).
- Segredos de webhook e IdP criptografados em repouso com `OJU_FERNET_KEY`.
- Uploads validados por tamanho e tipo; caminhos de importação restritos ao
  media root.

## Responsabilidades do deployer

- TLS e DNS.
- Criptografia em repouso (LUKS/SSE) — registrada como pendência no RIPD.
- Backup e teste de restore.
- Rotação de `OJU_SECRET_KEY`, `OJU_FERNET_KEY`, chaves de API e credenciais de
  nuvem.
- Revisão periódica de grupos e acessos.

## Referências

- [Checklist LGPD](/security/lgpd-checklist/)
- [Marco Civil](/security/marco-civil/)
- [Retenção](/security/retention/)
- [Resposta a incidentes](/security/incident-response/)

## Próximos passos

- [Administração](/user-guide/administration/)
- [Referência de ambiente](/reference/environment/)
