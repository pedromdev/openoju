---
title: Events and review
description: Understand how analysis generates events and how to review each occurrence.
---

An **event** is a motion interval detected by the analysis. The event stores its
start and end, score, bounding box, thumbnail, clip, and the result of human
review.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Video detail with timeline and events](/screens/video-detail.png)

*Video detail: player, timeline, and event list.*

## How analysis works

The worker samples frames at `OJU_SAMPLE_FPS` (1 fps by default) and downsizes the
image to `OJU_ANALYSIS_WIDTH` (640 px). For each frame it:

1. applies the masks from the [camera profile](/user-guide/camera-profiles/);
2. computes the foreground with MOG2 and frame differencing;
3. detects global brightness changes (IR, dawn, lights) and resets the
   background without creating an event;
4. removes noise with morphology;
5. computes the score and the largest connected component;
6. aggregates frames into events with hysteresis, merging, and a minimum
   duration.

This brightness suppression avoids the classic false positive when a camera
switches from IR to color at dawn.

## What each event contains

| Field | Description |
|---|---|
| `start_s` / `end_s` | interval in seconds from the start of the video |
| `start_wallclock` | container/OSD time when available |
| `score` | peak detection confidence |
| `bbox` | largest component in the peak frame |
| thumbnail | frame at the **midpoint** of the event |
| clip | short MP4 excerpt around the event |
| status | pending, confirmed, or discarded |

The midpoint thumbnail shows the most representative moment of the passing, rather
than the first frame where motion began.

## Reviewing

In the video's event list:

- **Play** seeks the player to the start of the event.
- **Clip** opens the MP4 excerpt.
- **Confirm** marks the event as reviewed and relevant.
- **Discard** marks it as a false positive.

Review requires the `events.review` permission and generates an audit trail.

:::tip
Operations teams usually review the highest-score, longest events first. Use the
list filters to reduce the volume before opening each event.
:::

## Reprocessing

If you changed the profile or the analysis settings, use **Reanalyze** in the
video detail. A new job is queued, and the previous events are replaced when it
finishes.

Reanalysis does not duplicate the video: SHA-256 deduplication still applies.

## Queue and progress

- Jobs live in Postgres and are consumed with `SKIP LOCKED`, allowing more than
  one worker.
- Progress reaches the browser via SSE (`/jobs/{id}/events`).
- The job log is served by `/jobs/{id}/log` and, with S3 storage, lives in object
  storage — readable from any API replica.
- Jobs can be canceled by anyone with `jobs.cancel`.

## Webhooks

When an event is created, the transactional outbox records `event.created`. At the
end of analysis, `analysis.completed` or `analysis.failed`. The dispatcher delivers
webhooks with HMAC and retries. See the contract in
[Webhooks](/reference/webhooks/).

## Next steps

- [Camera profiles](/user-guide/camera-profiles/)
- [Webhooks](/reference/webhooks/)
- [Retention and disposal](/security/retention/)
