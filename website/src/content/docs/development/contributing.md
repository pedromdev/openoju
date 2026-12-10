---
title: Contribuindo
description: Setup de desenvolvimento, padrões de PR e testes obrigatórios.
---

## Setup

Requisitos: Python 3.12+, Node.js 24+, Docker e FFmpeg.

```bash
make install
cp .env.example .env
# edite .env
make test
```

Backend isolado:

```bash
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend && npm start
```

## Antes de abrir um PR

- Rode `make test` e `cd frontend && npm test` (ou `npm run build`).
- Adicione testes para mudanças de comportamento. Mudanças de segurança e de
  isolamento entre organizações exigem teste provando que o acesso cross-tenant
  retorna 404.
- Mantenha a API sob `/api/v1` compatível dentro da mesma major.
- Nunca faça commit de segredos, footage real de câmeras ou dados pessoais.
  Fixtures de teste devem ser sintéticas.
- Atualize o `CHANGELOG.md` para mudanças visíveis ao usuário.
- Migrations devem ser aditivas e reversíveis quando possível.

## Commits

Conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:` e `chore:`.

## Documentação

O site fica em `website/` e é publicado no GitHub Pages:

```bash
cd website
npm ci
npm run dev        # preview local
npm run check      # tipos e links
npm run build      # build de produção
```

- Conteúdo em `website/src/content/docs/`.
- PT-BR é a locale raiz; EN em `en/` e ZH em `zh-cn/` com os mesmos caminhos.
- Links internos absolutos (`/getting-started/overview/`) recebem o base path no
  build.
- Páginas sem tradução caem no fallback com aviso.
- Prints só podem vir da demo sintética
  (`scripts/screenshots/`); nunca use footage real.

## Segurança

Não abra issue pública para vulnerabilidades. Siga o `SECURITY.md`.

## Licença

Ao contribuir, você concorda que sua contribuição é licenciada sob Apache-2.0.

## Próximos passos

- [Testes e CI](/development/testing/)
- [Changelog](/project/changelog/)
