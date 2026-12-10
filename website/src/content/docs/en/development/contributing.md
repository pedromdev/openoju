---
title: Contributing
description: Development setup, PR standards, and required tests.
---

## Setup

Requirements: Python 3.12+, Node.js 24+, Docker, and FFmpeg.

```bash
make install
cp .env.example .env
# edite .env
make test
```

Backend in isolation:

```bash
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend && npm start
```

## Before opening a PR

- Run `make test` and `cd frontend && npm test` (or `npm run build`).
- Add tests for behavior changes. Security and cross-organization isolation
  changes require a test proving cross-tenant access returns 404.
- Keep the `/api/v1` API compatible within the same major.
- Never commit secrets, real camera footage, or personal data. Test fixtures must
  be synthetic.
- Update `CHANGELOG.md` for user-visible changes.
- Migrations should be additive and reversible when possible.

## Commits

Conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, and `chore:`.

## Documentation

The site lives in `website/` and is published to GitHub Pages:

```bash
cd website
npm ci
npm run dev        # preview local
npm run check      # tipos e links
npm run build      # build de produção
```

- Content in `website/src/content/docs/`.
- PT-BR is the root locale; EN in `en/` and ZH in `zh-cn/` with the same paths.
- Absolute internal links (`/getting-started/overview/`) get the base path at
  build time.
- Pages without a translation fall back with a warning.
- Screenshots may only come from the synthetic demo
  (`scripts/screenshots/`); never use real footage.

## Security

Do not open a public issue for vulnerabilities. Follow `SECURITY.md`.

## License

By contributing, you agree that your contribution is licensed under Apache-2.0.

## Next steps

- [Testing and CI](/development/testing/)
- [Changelog](/project/changelog/)
