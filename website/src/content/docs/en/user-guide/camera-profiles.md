---
title: Camera profiles
description: Use masks and ROI to reduce false positives per scene.
---

A **camera profile** describes what to ignore in the image before detection. It is
applied to the downscaled analysis frame and can be reused by multiple videos.

:::note
The OpenOju interface is currently available in Portuguese only. The screenshots on this page show the Portuguese UI.
:::

![Profile editor with normalized masks](/screens/camera-profiles.png)

*Profile editor: normalized masks and preview over the image.*

## When to create a profile

Create one profile per camera or per scene type when there is:

- a clock/OSD that changes every second;
- a fixed camera name or logo;
- areas with expected motion that do not matter (tree, street, traffic light);
- private regions that must not be analyzed.

Without masks, clock digits can generate events every second.

## Masks

Each mask is a rectangle normalized to the frame:

| Field | Range | Description |
|---|---|---|
| `x`, `y` | 0–1 | top-left corner |
| `w`, `h` | 0–1 | width and height |

The UI edits in percentages and converts to fractions. Masks are applied before
the foreground calculation, so the masked area contributes neither to the score
nor to the bounding box.

Example profile for a camera with an OSD in the top right and a name in the
bottom left:

| Region | X | Y | Width | Height |
|---|---:|---:|---:|---:|
| Top-right clock/OSD | 72% | 2% | 26% | 7% |
| Bottom-left camera name | 0% | 90% | 30% | 10% |

## ROI

`roi` limits analysis to a region of interest. Use it when only part of the scene
matters (gate, hallway, garage). The ROI is stored as JSON and preserved by the
UI; masks continue to be applied inside it.

## Global configuration

Some parameters apply to all profiles and come from the environment:

| Variable | Default | Effect |
|---|---:|---|
| `OJU_SAMPLE_FPS` | `1.0` | frames analyzed per second |
| `OJU_ANALYSIS_WIDTH` | `640` | width of the downscaled frame |
| `OJU_ENABLE_VAAPI` | `true` | accelerated decode when available |

Increasing the FPS improves sensitivity to fast movement at the cost of CPU.
Reducing the width speeds up analysis and loses small details.

## Best practices

1. Use the camera's reference video to draw the masks.
2. Do not mask the entire area of interest: start with the fixed regions.
3. Reanalyze the video after changing the profile and compare the event count.
4. Name profiles by location (`Gate`, `Garage`) to make operations easier.
5. Avoid overly generic profiles; wrong masks hide real motion.

## API

Profiles are scoped by organization:

```http
GET    /api/v1/orgs/{slug}/profiles
POST   /api/v1/orgs/{slug}/profiles
PUT    /api/v1/orgs/{slug}/profiles/{id}
DELETE /api/v1/orgs/{slug}/profiles/{id}
```

Writes require `profiles.manage`.

## Next steps

- [Events and review](/user-guide/events/)
- [Environment variables](/reference/environment/)
