---
title: Retenção e descarte
description: Prazos padrão, legal hold e expurgo automático.
---

## Tabela de retenção

| Dado | Prazo padrão | Configurável | Observações |
|---|---:|---|---|
| Originais de vídeo | 30 dias | Sim, por organização | base para reprocessamento |
| Proxies MP4 | 30 dias | Sim | derivados do original |
| Clipes de eventos | 30 dias | Sim | derivados do original |
| Thumbnails | 30 dias | Sim | derivados do original |
| Metadados de eventos | 12 meses | Sim | revisão e histórico |
| Access logs | 6 meses | Não abaixo de 6 meses | Marco Civil |
| Audit logs | 12 meses | Não abaixo de 12 meses | ações administrativas |
| Sessões | 30 dias | Sim | revogação antecipada permitida |
| Convites | 7 dias | Sim | expiram automaticamente |
| Webhook deliveries | 30 dias | Sim | diagnóstico |
| Upload sessions incompletas | 48 horas | Sim | limpeza automática |

## Variáveis

```bash
OJU_RETENTION_MEDIA_DAYS=30
OJU_RETENTION_ACCESS_LOG_MONTHS=6
OJU_RETENTION_AUDIT_MONTHS=12
OJU_RETENTION_SESSION_DAYS=30
OJU_RETENTION_WEBHOOK_DAYS=30
OJU_MAINTENANCE_INTERVAL_S=3600
```

## Regras

1. Legal hold sobrepõe qualquer prazo e suspende o descarte.
2. Obrigação legal específica pode exigir retenção maior, com registro.
3. O expurgo roda no maintenance e registra contagem por tipo.
4. Falhas de expurgo geram alerta operacional.
5. Dados descartados não podem ser recuperados de backups dentro do prazo de
   rotação definido pelo deployer.
6. Logs de descarte são preservados sem conteúdo pessoal.

## Implementação

- Job de retenção dedicado (`app.maintenance`).
- Consultas sempre filtradas por organização.
- Métricas: itens removidos, bytes liberados, erros.

## Pendências

- Definir retenção de backups por deployer.
- Implementar SSE/LUKS para mídia em repouso.

## Próximos passos

- [Privacidade e DSR](/user-guide/privacy/)
- [Marco Civil](/security/marco-civil/)
