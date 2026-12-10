# OpenOju docs site

Source of the documentation published at
<https://pedromdev.github.io/openoju/>.

Built with [Astro](https://astro.build/) and
[Starlight](https://starlight.astro.build/). Content is Markdown in
`src/content/docs/`.

## Languages

- Portuguese (pt-BR) is the root locale: `src/content/docs/`
- English: `src/content/docs/en/`
- Simplified Chinese: `src/content/docs/zh-cn/`

Pages share the same relative path across locales. A missing translation falls
back to Portuguese with a built-in notice.

## Commands

```bash
npm ci
npm run dev      # local preview
npm run check    # types + content
npm run build    # production build (includes Pagefind and link validation)
npm run preview  # serve the production build
```

Search only works in a production build: run `npm run build && npm run preview`.

## Structure

```text
src/content/docs/        pt-BR pages
src/content/docs/en/     English pages
src/content/docs/zh-cn/  Simplified Chinese pages
src/assets/brand/        logo and brand assets
src/styles/custom.css    brand palette (Ink/Emerald)
public/screens/          screenshots used by the guides
public/og.png            social preview image
```

## Internal links

Write absolute links (`/getting-started/quickstart/`). A remark plugin prefixes
the Astro `base` path at build time, so the same content works on the project
page and on a custom domain.

The links validator fails the build on broken internal links and anchors.

## Screenshots

Screenshots are generated from an isolated demo stack with synthetic footage:

```bash
make screens-up
make screens-seed
make screens-capture
make screens-down
```

Never commit real camera footage. See `../scripts/screenshots/`.

## Translations

`scripts/i18n/status.py` reports missing/stale pages.
`scripts/i18n/translate.py` drafts translations with an OpenAI-compatible
endpoint; review before merging. Terminology lives in `i18n/glossary.json`.

## Deployment

`.github/workflows/docs.yml` builds the site and deploys it to GitHub Pages on
pushes to `main` that touch `website/`.

The site is published at <https://pedromdev.github.io/openoju/> by the `Docs`
workflow after every push to `main` that touches `website/`.
