# Compose local autocontido

O `compose.local.yml` roda o OpenOju completo sem montar diretórios do host.
Postgres, MinIO, dados e mídia ficam em volumes Docker nomeados.

## Subir

```bash
make local-up
```

O `scripts/local-env.sh` cria `.env.local` com permissão `600`, gera as chaves e
usa a API em `http://localhost:8000` por padrão. Se a porta já estiver ocupada:

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## O que é usado

| Componente | Persistência |
|---|---|
| Postgres | volume `openoju-local_postgres` |
| MinIO | volume `openoju-local_minio` |
| Dados/logs de job | volume `openoju-local_data` |
| Mídia/scratch | volume `openoju-local_media` |

Nenhum bind mount de `/srv`, `/mnt`, home ou `./data` é criado. A importação por
caminho e o watcher de pasta ficam desabilitados; uploads vão pela UI/API para o
MinIO.

## Operação

```bash
make local-logs
make local-down      # preserva volumes
make local-reset     # remove volumes e todos os dados
```

O setup inicial usa o token de `.env.local`:

```bash
grep '^OJU_SETUP_TOKEN=' .env.local
```

## Diferença para produção

Produção usa Kubernetes e o wizard `scripts/provision.py`. O Compose é apenas
para desenvolvimento/avaliação local; não é o caminho de produção.
