---
title: Brand
description: Name, taglines, palette, assets, and cultural boundaries.
---

## Name

**OpenOju** — `Open` (open-source, open eye) + `Ojú`, a Yoruba word for
**eyes, face, that which observes**. The name is not the name of an orisha and
does not represent religious practices.

| Context | Form |
|---|---|
| Product, UI, titles | `OpenOju` |
| Slug, package, image, path | `openoju` |
| Environment variables | `OJU_` |
| Containers | `openoju-api`, `openoju-worker`, `openoju-dispatcher`, `openoju-maintenance` |

Repository: `github.com/pedromdev/openoju`.
Image: `ghcr.io/pedromdev/openoju`.

## Taglines

- PT-BR: **Olhos abertos para o que a câmera viu.**
- EN: **Open eyes on what the camera saw.**

Short description:

> Self-hosted, open-source review of motion events from security cameras.
> Multi-tenant, SSO, API keys, S3 storage and LGPD-ready audit.

## Cultural boundaries

- Do not use ritual images, necklaces, orisha tools, or sacred symbols.
- Do not associate the product with spiritual protection or religious metaphors.
- Keep the symbol abstract: a geometric lens, without eyelashes or a detailed
  iris.
- In public materials, include the note:

> **About the name** — *Ojú* is a Yoruba word for "eyes" or "face". The name is
> a cultural reference to the idea of attentive observation, not a reference to
> orishas or religious practices.

## Palette

| Token | Hex | Use |
|---|---|---|
| Ink | `#0B1220` | main background, icon background |
| Slate | `#1E293B` | surfaces, borders |
| Emerald | `#34D399` | primary color, lens ring |
| Amber | `#FBBF24` | detected event |
| Mist | `#E2E8F0` | main text |

The documentation uses the same palette in light and dark themes.

## Assets

| File | Use |
|---|---|
| `logo-mark.svg` | symbol for dark backgrounds |
| `logo-mark-light.svg` | symbol for light backgrounds |
| `logo-lockup.svg` | symbol + wordmark |
| `logo-lockup-card.svg` | card for README and presentations |
| `social-preview.png` | `og:image` and social preview |

The assets live in `docs/assets/brand/` and `website/src/assets/brand/`.

## Typography

The wordmark uses Inter (or the system sans-serif). Do not change the spacing
between the symbol and the text, and do not place the wordmark inside the ring.

## Next steps

- [License](/project/license/)
- [Changelog](/project/changelog/)
