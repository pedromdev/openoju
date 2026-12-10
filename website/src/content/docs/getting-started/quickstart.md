---
title: Quickstart com Docker
description: Suba o OpenOju localmente com volumes isolados e envie o primeiro vídeo.
---

Este caminho sobe o OpenOju completo em um único host, sem montar diretórios
sensíveis do host. Postgres, MinIO, dados e mídia ficam em volumes Docker
nomeados.

## Requisitos

- Docker 24+ com Compose v2
- Python 3.12 (usado pelo script que gera o `.env.local`)
- 4 GB de RAM livres (a análise usa OpenCV)

## Subir

```bash
make local-up
```

O alvo `local-up` roda `scripts/local-env.sh` e sobe o
`compose.local.yml`. Na primeira execução ele:

1. gera `.env.local` com permissão `600` e chaves aleatórias;
2. constrói a imagem da API/worker;
3. aplica as migrations;
4. inicia Postgres, MinIO, API, worker, dispatcher e maintenance.

Serviços:

| Serviço | URL |
|---|---|
| Aplicação | `http://localhost:8000` |
| MinIO (S3) | `http://localhost:9000` |

Se a porta 8000 estiver ocupada:

```bash
OJU_LOCAL_API_PORT=8080 OJU_LOCAL_MINIO_PORT=9000 ./scripts/local-env.sh
make local-up
```

## Setup inicial

Pegue o token de setup:

```bash
grep OJU_SETUP_TOKEN .env.local
```

Abra `http://localhost:8000`. A aplicação redireciona para `/setup` enquanto a
instalação não tiver uma organização.

![Tela de login local](/screens/login.png)

*Login local com e-mail e senha.*

Informe:

- token de setup;
- nome e slug da organização;
- e-mail, senha e nome do owner.

O setup cria a organização, o owner, os grupos `Owner`, `Admin`, `Operator` e
`Viewer`, e o perfil de câmera `Default`.

## Envie o primeiro vídeo

Gere um clipe sintético (não use footage real em testes):

```bash
./scripts/make_sample.sh /tmp/moving.mp4 20 640x360
```

Na UI, abra **Vídeos** e envie o arquivo. A análise começa automaticamente e o
progresso aparece na tela. Ao terminar, o vídeo lista os eventos detectados.

:::tip
O clipe padrão do `make_sample.sh` é uma cena escura com um quadrado branco em
movimento — suficiente para gerar eventos e testar a revisão sem expor imagens
reais.
:::

## O que esperar

- O vídeo aparece na lista com thumbnail, duração e contagem de eventos.
- O detalhe mostra player, timeline e os eventos.
- Cada evento tem thumbnail no ponto médio, score e ações **Confirmar** e
  **Descartar**.
- O progresso da análise continua visível se você recarregar a página.

## Parar e limpar

```bash
make local-down    # para os containers e preserva os volumes
make local-reset   # remove containers e volumes (apaga tudo)
make local-logs    # acompanha os logs
```

## Próximos passos

- [Setup inicial](/getting-started/initial-setup/)
- [Vídeos e uploads](/user-guide/videos/)
- [Eventos e revisão](/user-guide/events/)
