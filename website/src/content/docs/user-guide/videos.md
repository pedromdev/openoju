---
title: Vídeos e uploads
description: Envie, importe, deduplique e exclua vídeos com segurança.
---

A tela **Vídeos** é o catálogo da organização. Cada item representa um arquivo de
vídeo e o resultado da análise de movimentação.

![Lista de vídeos com thumbnails e contagem de eventos](/screens/videos-list.png)

*Lista de vídeos com thumbnail, duração e eventos detectados.*

## Formas de ingestão

| Forma | Uso | Autenticação |
|---|---|---|
| Upload pela UI | arquivos locais, um ou vários | sessão + CSRF |
| Upload em partes | arquivos grandes, com retomada | sessão + CSRF |
| Importação por caminho | lote já presente no diretório de mídia | sessão + permissão `videos.upload` |
| API de ingestão | pipelines de máquina | API key `ingest:write` |

### Upload pela UI

1. Abra **Vídeos** e clique em **Enviar**.
2. Selecione um ou mais arquivos.
3. Opcionalmente escolha um [perfil de câmera](/user-guide/camera-profiles/).
4. Acompanhe o progresso; a análise é enfileirada automaticamente.

Arquivos acima do limite de parte usam upload em chunks, com retry por parte. O
limite global é `OJU_UPLOAD_MAX_BYTES` (60 GiB por padrão) e o tamanho de parte
vem de `OJU_S3_PART_SIZE`.

![Lista de vídeos em tela mobile](/screens/videos-list-mobile.png)

*Em telas pequenas, os cards se reorganizam em uma coluna.*

### Importação por caminho

Quando o deployer monta um diretório de importação no host, a UI consegue
importar arquivos já existentes sem copiá-los pelo navegador. Requer:

- `OJU_MEDIA_ROOT` acessível pela API e pelo worker;
- `OJU_IMPORT_HOST_DIR` apontando para o diretório de importação;
- permissão `videos.upload`.

No Compose local autocontido a importação por caminho fica desabilitada de
propósito; use upload pela UI.

## Deduplicação

O OpenOju calcula SHA-256 do conteúdo e deduplica **por organização**. Reenviar
o mesmo arquivo devolve o vídeo e o job existentes em vez de criar duplicata.
Isso vale para upload multipart, chunks e ingestão por API key.

:::note
Deduplicação é por organização: duas organizações podem ter o mesmo arquivo sem
compartilhar metadados, storage ou eventos.
:::

## Proxy e originais

- O **original** é preservado para reprocessamento.
- Um **proxy MP4** é gerado para playback no navegador.
- A análise usa o proxy quando disponível e cai para o original se necessário.

O stream da API suporta `Range`, então o player permite seek sem baixar o
arquivo inteiro. Em storage S3, o playback usa URL assinada.

## Excluir vídeos

A exclusão exige a permissão `videos.manage` e remove:

- o vídeo e os eventos associados;
- thumbnails, clipes e proxy;
- o objeto no storage.

É possível excluir em lote pela seleção múltipla. Vídeos em análise ou sob
**legal hold** não são excluídos; a UI informa o motivo por item.

:::caution
A exclusão é permanente. Não há lixeira. Para preservar evidências, aplique
legal hold antes de qualquer operação de limpeza.
:::

## Storage

| Backend | `OJU_STORAGE_BACKEND` | Observações |
|---|---|---|
| Local | `local` | exige volume compartilhado entre API e worker |
| S3-compatível | `s3` | MinIO, AWS S3, GCS interop, Magalu |
| Azure Blob | `azure` | backend nativo, com Workload Identity no AKS |

Com S3/Azure, uploads gravam direto no bucket via URL assinada e logs de job vão
para o object storage, permitindo múltiplas réplicas de API.

## Limites e cotas

- Tamanho máximo por upload: `OJU_UPLOAD_MAX_BYTES`.
- Parte mínima de multipart S3: 5 MiB (exceto a última).
- Retenção de mídia: `OJU_RETENTION_MEDIA_DAYS` (padrão 30 dias).
- Sessões de upload incompletas são limpas pelo maintenance.

## Próximos passos

- [Eventos e revisão](/user-guide/events/)
- [Perfis de câmera](/user-guide/camera-profiles/)
- [Retenção e descarte](/security/retention/)
