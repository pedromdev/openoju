---
title: Subprocessadores
description: Lista pública de terceiros que podem tratar dados.
---

> Lista pública de subprocessadores por deployer. Atualize ao contratar ou
> remover serviços.

| Subprocessador | Finalidade | Dados tratados | Localização | DPA | Observações |
|---|---|---|---|---|---|
| Cloudflare | CDN, TLS e tunnel | tráfego HTTP, IP | global | sim | não armazena vídeo por padrão |
| Provedor de hospedagem | VMs, armazenamento e rede | todos os dados | definir | sim | inclui Postgres e MinIO |
| Provedor OIDC | autenticação SSO | e-mail, nome, subject | definir | sim | roles do IdP não são usadas |
| Serviço de e-mail | convites e notificações | e-mail, nome | definir | sim | opcional |
| Destino de webhook | notificação de eventos | metadados de evento | definir | sim | configurado por organização |

## Regras

1. Nenhum subprocessador pode receber mais dados do que o necessário.
2. Novos subprocessadores exigem avaliação de segurança e atualização desta
   lista.
3. Transferência internacional deve ser avaliada e documentada.
4. Contratos devem prever notificação de incidentes e direito de auditoria.

## Histórico de alterações

| Data | Alteração |
|---|---|
| 2026-11-14 | Lista inicial criada |

## Próximos passos

- [DPA](/security/dpa/)
- [Checklist LGPD](/security/lgpd-checklist/)
