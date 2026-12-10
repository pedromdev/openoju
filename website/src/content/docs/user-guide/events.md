---
title: Eventos e revisão
description: Entenda como a análise gera eventos e como revisar cada ocorrência.
---

Um **evento** é um intervalo de movimentação detectado pela análise. O evento
guarda início e fim, score, bounding box, thumbnail, clipe e o resultado da
revisão humana.

![Detalhe do vídeo com timeline e eventos](/screens/video-detail.png)

*Detalhe do vídeo: player, timeline e lista de eventos.*

## Como a análise funciona

O worker amostra frames em `OJU_SAMPLE_FPS` (1 fps por padrão) e reduz a imagem
para `OJU_ANALYSIS_WIDTH` (640 px). Para cada frame:

1. aplica as máscaras do [perfil de câmera](/user-guide/camera-profiles/);
2. calcula o foreground com MOG2 e a diferença entre frames;
3. detecta mudança global de luminosidade (IR, amanhecer, luzes) e reseta o
   background sem criar evento;
4. remove ruído com morfologia;
5. calcula o score e o maior componente conectado;
6. agrega os frames em eventos com histerese, merge e duração mínima.

Essa supressão de luminosidade evita o clássico falso positivo de troca de IR
para colorido no amanhecer.

## O que cada evento contém

| Campo | Descrição |
|---|---|
| `start_s` / `end_s` | intervalo em segundos desde o início do vídeo |
| `start_wallclock` | horário do container/OSD quando disponível |
| `score` | pico de confiança da detecção |
| `bbox` | maior componente no frame de pico |
| thumbnail | frame no **ponto médio** do evento |
| clip | trecho MP4 curto ao redor do evento |
| status | pendente, confirmado ou descartado |

A thumbnail no ponto médio mostra o momento mais representativo da passagem, em
vez do primeiro frame em que o movimento começou.

## Revisar

Na lista de eventos do vídeo:

- **Reproduzir** posiciona o player no início do evento.
- **Clipe** abre o MP4 do trecho.
- **Confirmar** marca o evento como revisado e relevante.
- **Descartar** marca como falso positivo.

A revisão exige a permissão `events.review` e gera trilha de auditoria.

:::tip
Times de operação costumam revisar primeiro os eventos de maior score e duração.
Use os filtros da lista para reduzir o volume antes de abrir cada evento.
:::

## Reprocessar

Se você mudou o perfil ou a configuração de análise, use **Reanalisar** no
detalhe do vídeo. Um novo job é enfileirado e os eventos anteriores são
substituídos ao final.

Reanálises não duplicam o vídeo: a deduplicação por SHA-256 continua valendo.

## Fila e progresso

- Jobs ficam no Postgres e são consumidos com `SKIP LOCKED`, permitindo mais de
  um worker.
- O progresso chega ao navegador por SSE (`/jobs/{id}/events`).
- O log do job é servido por `/jobs/{id}/log` e, com storage S3, fica no object
  storage — legível de qualquer réplica da API.
- Jobs podem ser cancelados por quem tem `jobs.cancel`.

## Webhooks

Quando um evento nasce, o outbox transacional registra `event.created`. Ao fim
da análise, `analysis.completed` ou `analysis.failed`. O dispatcher entrega os
webhooks com HMAC e retentativas. Veja o contrato em
[Webhooks](/reference/webhooks/).

## Próximos passos

- [Perfis de câmera](/user-guide/camera-profiles/)
- [Webhooks](/reference/webhooks/)
- [Retenção e descarte](/security/retention/)
