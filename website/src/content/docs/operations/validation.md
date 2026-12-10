---
title: Validação
description: Prove que API, storage, análise e borda funcionam de ponta a ponta.
---

## Health

```bash
curl -fsS https://openoju.example.com/api/health
```

A resposta traz `status` (`ok` ou `degraded`) e espaço em disco. `degraded`
indica volume de mídia indisponível; a API continua respondendo e não entra em
loop de restart.

## Doctor e plan

```bash
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
```

O `doctor` confere binários, credenciais, kubeconfig e plugins. O `plan` grava
`render.yaml` com o manifesto do Helm e o plano do Terraform.

## E2E

`scripts/e2e.py` cobre o caminho de primeira utilização contra qualquer
instância:

```bash
python3 scripts/make_sample.sh /tmp/moving.mp4
python3 scripts/e2e.py --token "$OJU_SETUP_TOKEN" \
  --video /tmp/moving.mp4 --log-reads 6
```

| Etapa | O que valida |
|---|---|
| health / setup / login | API, token, sessão e CSRF |
| upload simples | `POST /videos/upload` multipart |
| upload chunked | `init` → `PUT parts` → `complete` |
| upload presigned | API key → URLs assinadas → `complete` |
| análise | worker baixa do storage, roda OpenCV e conclui o job |
| log do job | `GET /jobs/{id}/log` com 2 réplicas |
| mídia | stream, thumbnail, eventos, thumbnail e clipe |
| rate limit | 429 após N tentativas de login (opcional) |

:::note
Use somente mídia sintética. O `make_sample.sh` gera uma cena escura com um
quadrado em movimento; nunca versione footage real nem dados de clientes.
:::

## Matriz do CI

O CI roda o E2E em um cluster `kind` com duas réplicas de API, Postgres e MinIO:

- migrations em Job de hook;
- log de job servido do object storage;
- rate limit compartilhado em `OJU_RATE_LIMIT_BACKEND=postgres`;
- upload multipart com parte mínima de 5 MiB.

## Benchmark CPU x VAAPI

Trecho de referência 1280×720, H.264, 5 minutos:

| Pipeline | CPU | VAAPI | Ganho |
|---|---:|---:|---:|
| Decode + 1 fps + 640×360 + pipe | 29,13 s | 11,79 s | 2,47× |
| Analyzer completo | 39,58 s | 16,69 s | 2,37× |
| Eventos detectados | 2 | 2 | idênticos |

O decoder `auto` prefere VAAPI para H.264/H.265 quando o device existe e cai para
CPU automaticamente. O proxy H.264 continua sendo remux (`-c:v copy`), sem
encode.

## Filtro de luminosidade

Mudanças globais de luminosidade (IR → colorido no amanhecer, luzes acendendo)
são detectadas por média e razão de diferença. O frame é descartado e o
background é resetado, evitando um evento falso de vários minutos.

## Thumbnail no ponto médio

As thumbnails usam o ponto médio do evento e `?v=mid` na URL, com
`Cache-Control: no-cache`. O script `scripts/backfill_thumbnails.py` regenera
thumbnails existentes sem reanalisar o vídeo.

## Checklist de aceite

- [ ] `/api/health` ok
- [ ] login e CSRF funcionam
- [ ] upload simples, chunked e presigned
- [ ] job conclui e o log é legível
- [ ] stream responde `206` para `Range`
- [ ] eventos têm thumbnail e clipe
- [ ] URL assinada abre no navegador
- [ ] webhooks entregues com assinatura válida
- [ ] retenção executa e registra contagem

## Próximos passos

- [Verificação por nuvem](/provisioning/verification/)
- [Backup](/operations/backup/)
