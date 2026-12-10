---
title: Privacidade e DSR
description: Configure retenção, legal hold e atendimento a titulares.
---

O OpenOju trata privacidade como operação, não como FAQ: retenção é configurável,
legal hold suspende descarte e cada organização tem um formulário público para
solicitações de titulares (DSR).

## Retenção

| Dado | Padrão | Variável |
|---|---:|---|
| Mídia (originais, proxies, clipes, thumbnails) | 30 dias | `OJU_RETENTION_MEDIA_DAYS` |
| Metadados de eventos | 12 meses | política da organização |
| Access logs | 6 meses | `OJU_RETENTION_ACCESS_LOG_MONTHS` |
| Audit logs | 12 meses | `OJU_RETENTION_AUDIT_MONTHS` |
| Sessões | 30 dias | `OJU_RETENTION_SESSION_DAYS` |
| Entregas de webhook | 30 dias | `OJU_RETENTION_WEBHOOK_DAYS` |
| Convites | 7 dias | fixo |
| Uploads incompletos | 48 horas | fixo |

O job de maintenance roda a cada `OJU_MAINTENANCE_INTERVAL_S` (1 hora) e registra
a contagem removida por tipo. Falhas geram alerta operacional.

:::caution
O Marco Civil exige guarda de logs de acesso por pelo menos 6 meses. Não
configure valores menores para `OJU_RETENTION_ACCESS_LOG_MONTHS`.
:::

## Legal hold

Legal hold suspende o descarte de um vídeo e dos eventos associados,
independentemente da política de retenção. Use para:

- investigação interna;
- ordem judicial;
- auditoria ou perícia;
- incidente de segurança.

O hold é registrado com autor, data e justificativa no audit log. A exclusão
manual também é bloqueada enquanto o hold estiver ativo.

## DSR — solicitações de titulares

Cada organização tem uma página pública:

```text
https://openoju.example.com/privacy/{slug}
```

Ela apresenta a política de privacidade vigente e o formulário de solicitação. O
fluxo recomendado:

1. O titular descreve a solicitação e informa um contato.
2. A organização verifica a identidade por canal independente.
3. O time com `data_subject_requests.manage` localiza os dados.
4. A resposta é registrada e enviada em até 15 dias.
5. Ações de exportação e exclusão ficam no audit log.

![Página pública de privacidade e formulário DSR](/screens/privacy-public.png)

*Página pública por organização, com política e formulário de solicitação.*

## Exportação e exclusão

- A exportação deve excluir dados de terceiros que não sejam objeto do pedido.
- A exclusão remove mídia e metadados, salvo obrigação legal ou legal hold.
- Dados de outra organização nunca entram no resultado: o isolamento cross-tenant
  responde 404.
- O descarte é registrado sem conteúdo pessoal.

## Configurações da organização

A tela de privacidade permite editar:

- textos da política e do aviso de câmera;
- contato do encarregado (DPO);
- prazos de retenção permitidos;
- versão publicada da política.

Alterações exigem `privacy.manage` e são auditadas.

## Documentos de referência

- [Checklist LGPD](/security/lgpd-checklist/)
- [ROPA](/security/ropa/)
- [RIPD](/security/ripd/)
- [Política de retenção](/security/retention/)
- [Resposta a incidentes](/security/incident-response/)

## Próximos passos

- [Administração](/user-guide/administration/)
- [Templates de privacidade](/security/templates/)
