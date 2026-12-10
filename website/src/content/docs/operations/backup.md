---
title: Backup
description: Proteja Postgres, object storage e segredos com restore testado.
---

Backup do OpenOju tem três partes: banco, mídia e configuração. As três precisam
estar no mesmo plano de recuperação.

## Postgres

Use uma URL libpq (sem o sufixo `+psycopg` do SQLAlchemy):

```bash
pg_dump "$PG_DATABASE_URL" -Fc -f backup-openoju-$(date +%F).dump
```

Restore em um database vazio:

```bash
pg_restore -d "$PG_DATABASE_URL" --clean --if-exists \
  backup-openoju-YYYY-MM-DD.dump
```

Se o Postgres roda em container:

```bash
docker exec -i <container> pg_dump ... > backup.dump
docker exec -i <container> pg_restore ... < backup.dump
```

## MinIO / S3

```bash
mc alias set openoju https://s3-openoju.example.com \
  "$OJU_S3_ACCESS_KEY" "$OJU_S3_SECRET_KEY"
mc mirror --preserve openoju/openoju ./backup-minio
```

Restore:

```bash
mc mirror --preserve ./backup-minio openoju/openoju
```

Com Azure Blob, use `az storage blob download-batch` ou o mirror do storage
equivalente.

## Configuração

- Guarde `.env` (modo 600) ou o Secret do Kubernetes em cofre separado.
- `OJU_SECRET_KEY` invalida sessões e API keys se trocado.
- `OJU_FERNET_KEY` é necessário para descriptografar segredos de webhooks e IdP.
- `answers.yaml`, `values.yaml` e `outputs.json` do wizard devem ser versionados
  no cofre do ambiente.

:::caution
Sem `OJU_FERNET_KEY` os segredos de webhook e OIDC não podem ser recuperados.
Sem `OJU_SECRET_KEY` todas as sessões e API keys existentes deixam de funcionar.
:::

## RPO/RTO sugeridos

| Item | Frequência | RPO |
|---|---|---|
| Postgres | diário | 24h |
| MinIO/S3 | diário | 24h |
| Configuração | a cada mudança | imediato |

Teste o restore trimestralmente em um ambiente isolado. Um backup nunca testado
não é um backup.

## Ordem de restore

1. Restaure o Secret/configuração.
2. Restaure o Postgres.
3. Restaure o object storage.
4. Suba API, worker, dispatcher e maintenance.
5. Valide `/api/health`, login e um vídeo com eventos.

## Próximos passos

- [Upgrade](/operations/upgrade/)
- [Validação](/operations/validation/)
