---
title: Compose local
description: Ambiente autocontido com volumes nomeados, sem bind mounts do host.
---

O `compose.local.yml` roda o OpenOju completo sem montar diretórios do host.
Postgres, MinIO, dados e mídia ficam em volumes Docker nomeados.

## Subir

```bash
make local-up
```

O `scripts/local-env.sh` cria `.env.local` com permissão `600`, gera as chaves e
usa a API em `http://localhost:8000`.

Se a porta estiver ocupada:

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## Componentes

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

## Quando usar

| Cenário | Compose |
|---|---|
| Avaliar sem tocar no host | `compose.local.yml` / `make local-up` |
| Desenvolvimento com bind mounts | `docker-compose.yml` da raiz |
| Produção | Kubernetes |

## Screenshots da documentação

A demo de screenshots usa o mesmo compose com um projeto isolado:

```bash
./scripts/screenshots/demo_up.sh
./scripts/screenshots/demo_down.sh
```

Ela usa portas próprias (8099/9099), imagem `openoju:demo` e volumes
`openoju-demo_*`, sem tocar no seu ambiente local ou de produção. A mídia é
sempre sintética.

## Próximos passos

- [Quickstart](/getting-started/quickstart/)
- [Deploy em produção](/operations/deployment/)
