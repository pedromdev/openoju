---
title: Administração
description: Gerencie membros, grupos, API keys, SSO e logs de auditoria.
---

A área **Administração** concentra identidade, acesso e trilhas de auditoria da
organização.

![Administração com membros e grupos](/screens/administration.png)

*Administração: membros, grupos e permissões da organização.*

## Membros e convites

Membros entram por convite ou por provisionamento OIDC. Permissões:

| Ação | Permissão |
|---|---|
| ver membros | `members.view` |
| convidar | `members.invite` |
| editar/remover | `members.manage` |

Convites expiram em 7 dias e são registrados no audit log. O último owner não
pode ser removido.

## Grupos e permissões

Grupos são locais da organização. Claims do IdP não concedem permissão: o
vínculo entre usuário e grupo é explícito.

| Grupo | Permissões |
|---|---|
| `Owner` | todas, incluindo remover administradores |
| `Admin` | todas, exceto remover o último owner |
| `Operator` | upload, análise, revisão, exclusão e perfis |
| `Viewer` | leitura de vídeos, eventos, perfis e jobs |

Permissões disponíveis:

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

Grupos customizados permitem, por exemplo, um `Revisor` com `events.review` sem
`videos.manage`, ou um `Auditor` só com `audit.view`.

## API keys

API keys autenticam máquinas e pipelines de ingestão:

```text
oju_<prefix>_<secret>
```

- o segredo é armazenado com HMAC-SHA256, nunca em claro;
- a organização é implícita na credencial;
- escopos disponíveis: `ingest:write`, `videos:read`, `events:read`,
  `profiles:read`;
- expiração e revogação são obrigatórias na operação;
- `organization_id` no corpo da requisição é ignorado.

![Aba de API keys com escopo ingest:write](/screens/administration-api-keys.png)

*Aba de API keys: nome, escopos e revogação.*

Exemplo de ingestão:

```bash
curl -X POST https://openoju.example.com/api/v1/ingest/uploads \
  -H "Authorization: Bearer $OJU_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"filename":"portaria.mp4","size":12345678}'
```

Rotacione chaves periodicamente e revogue imediatamente qualquer credencial
exposta.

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

Com `AUTO_PROVISION=true`, o primeiro login cria o usuário no grupo padrão. Sem
isso, o usuário precisa ser convidado antes. O login local do owner permanece
disponível como break-glass.

:::caution
Não mapeie roles do IdP diretamente para permissões. O OpenOju ignora claims de
autorização de propósito: a fonte de verdade é o grupo local.
:::

## Logs

| Log | Conteúdo | Retenção padrão |
|---|---|---|
| Audit log | ações administrativas, com ator, recurso, IP e metadados | 12 meses |
| Access log | visualização, stream, download, exportação e exclusão | 6 meses |

O audit log é exigido para investigações e pedidos de titular. O access log
atende aos requisitos de guarda de logs do Marco Civil. Veja
[Marco Civil](/security/marco-civil/).

## Webhooks

Endpoints de webhook são gerenciados por organização e exigem
`webhooks.manage`. Cada endpoint tem segredo próprio (criptografado com
`OJU_FERNET_KEY`), lista de eventos e histórico de entregas. O contrato está em
[Webhooks](/reference/webhooks/).

## Próximos passos

- [Privacidade e DSR](/user-guide/privacy/)
- [Segurança](/security/overview/)
- [Variáveis de ambiente](/reference/environment/)
