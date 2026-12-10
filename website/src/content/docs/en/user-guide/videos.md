---
title: Videos and uploads
description: Upload, import, deduplicate, and delete videos safely.
---

The **Videos** screen is the organization's catalog. Each item represents a video
file and the result of its motion analysis.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Video list with thumbnails and event counts](/screens/videos-list.png)

*Video list with thumbnail, duration, and detected events.*

## Ingestion methods

| Method | Use | Authentication |
|---|---|---|
| Upload through the UI | local files, one or many | session + CSRF |
| Multipart upload | large files, resumable | session + CSRF |
| Import by path | batch already present in the media directory | session + `videos.upload` permission |
| Ingest API | machine pipelines | `ingest:write` API key |

### Upload through the UI

1. Open **Videos** and click **Upload**.
2. Select one or more files.
3. Optionally choose a [camera profile](/user-guide/camera-profiles/).
4. Watch the progress; analysis is queued automatically.

Files above the part limit use chunked upload, with per-part retry. The global
limit is `OJU_UPLOAD_MAX_BYTES` (60 GiB by default), and the part size comes from
`OJU_S3_PART_SIZE`.

![Video list on a mobile screen](/screens/videos-list-mobile.png)

*On small screens, the cards rearrange into a single column.*

### Import by path

When the deployer mounts an import directory on the host, the UI can import files
that already exist without copying them through the browser. Requires:

- `OJU_MEDIA_ROOT` accessible by the API and the worker;
- `OJU_IMPORT_HOST_DIR` pointing to the import directory;
- `videos.upload` permission.

In the self-contained local Compose setup, import by path is disabled on purpose;
use upload through the UI instead.

## Deduplication

OpenOju computes the SHA-256 of the content and deduplicates **per organization**.
Re-uploading the same file returns the existing video and job instead of creating
a duplicate. This applies to multipart upload, chunks, and ingestion via API key.

:::note
Deduplication is per organization: two organizations can hold the same file
without sharing metadata, storage, or events.
:::

## Proxy and originals

- The **original** is preserved for reprocessing.
- An **MP4 proxy** is generated for playback in the browser.
- Analysis uses the proxy when available and falls back to the original if
  necessary.

The API stream supports `Range`, so the player allows seeking without downloading
the entire file. On S3 storage, playback uses a signed URL.

## Deleting videos

Deletion requires the `videos.manage` permission and removes:

- the video and associated events;
- thumbnails, clips, and proxy;
- the object in storage.

You can delete in bulk via multi-select. Videos under analysis or under
**legal hold** are not deleted; the UI shows the reason per item.

:::caution
Deletion is permanent. There is no trash. To preserve evidence, apply legal hold
before any cleanup operation.
:::

## Storage

| Backend | `OJU_STORAGE_BACKEND` | Notes |
|---|---|---|
| Local | `local` | requires a volume shared between API and worker |
| S3-compatible | `s3` | MinIO, AWS S3, GCS interop, Magalu |
| Azure Blob | `azure` | native backend, with Workload Identity on AKS |

With S3/Azure, uploads write directly to the bucket via signed URL, and job logs
go to object storage, allowing multiple API replicas.

## Limits and quotas

- Maximum size per upload: `OJU_UPLOAD_MAX_BYTES`.
- Minimum S3 multipart part: 5 MiB (except the last one).
- Media retention: `OJU_RETENTION_MEDIA_DAYS` (30 days by default).
- Incomplete upload sessions are cleaned up by maintenance.

## Next steps

- [Events and review](/user-guide/events/)
- [Camera profiles](/user-guide/camera-profiles/)
- [Retention and disposal](/security/retention/)
