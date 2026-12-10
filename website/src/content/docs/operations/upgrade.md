---
title: Upgrade
description: Atualize a aplicação, rode migrations e valide sem perder dados.
---

## Antes de começar

1. Leia o `CHANGELOG.md` da versão alvo.
2. Faça backup do Postgres e do object storage.
3. Verifique se há migrations destrutivas ou mudanças de variável.

## Docker Compose

```bash
docker compose pull
docker compose run --rm api alembic upgrade head
docker compose up -d
```

## Kubernetes

O chart já roda `alembic upgrade head` em Job de hook. Atualize a imagem e os
values:

```bash
helm upgrade openoju deploy/helm/openoju \
  --namespace openoju \
  -f deploy/helm/openoju/values.yaml \
  --set image.tag=vX.Y.Z
```

Acompanhe o rollout:

```bash
kubectl -n openoju rollout status deploy/openoju-openoju
kubectl -n openoju logs job/openoju-openoju-migrate
```

## Validação pós-upgrade

```bash
curl -fsS https://openoju.example.com/api/health
```

- faça login;
- envie um vídeo pequeno e aguarde a análise;
- confirme que webhooks e retenção continuam funcionando;
- monitore erros por 24h.

## Rollback

- Reverta a tag da imagem.
- Migrations destrutivas exigem restore do backup; as migrations deste projeto
  são aditivas por padrão.
- Nunca reutilize um `OJU_SETUP_TOKEN` já consumido.
- Se o hook de migrations falhar, remova o Job antes de tentar de novo:

```bash
kubectl -n openoju delete job openoju-openoju-migrate --ignore-not-found
```

## Compatibilidade

- A API é versionada em `/api/v1` e mantém compatibilidade dentro da mesma
  major.
- Mudanças de variável de ambiente são registradas no changelog.
- O prefixo `OJU_` substituiu `CAMERA_` em uma breaking change já concluída.

## Próximos passos

- [Backup](/operations/backup/)
- [Validação](/operations/validation/)
