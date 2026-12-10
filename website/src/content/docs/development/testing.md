---
title: Testes e CI
description: Suíte de testes, fixtures sintéticas e jobs do GitHub Actions.
---

## Backend

```bash
make test
# ou
PYTHONPATH=backend .venv/bin/python -m pytest backend/tests -q
```

A suíte cobre autenticação, CSRF, tenancy, API keys, uploads, análise,
thumbnails, webhooks, retenção e DSR. SQLite é usado apenas nos testes;
produção usa Postgres.

Fixtures de vídeo são geradas com `ffmpeg lavfi` — nenhuma footage real entra no
repositório.

## Frontend

```bash
cd frontend && npm test
cd frontend && npm run build
```

Testes de componente e build de produção rodam no CI.

## Scripts

```bash
pytest scripts/tests -q
```

O wizard de provisionamento tem testes próprios, incluindo o guarda que falha se
um workflow referenciar credenciais de nuvem.

## CI

`.github/workflows/ci.yml` roda:

| Job | O que valida |
|---|---|
| `backend` | pytest com FFmpeg instalado |
| `storage-azurite` | integração com Azure Blob via Azurite |
| `frontend` | testes e build Angular |
| `chart` | `helm lint`, `helm template`, kubeconform |
| `terraform` | `terraform validate` nos stacks |
| `wizard` | testes do `provision.py` |
| `e2e` | cluster `kind` com 2 réplicas de API, Postgres e MinIO |

O E2E usa `scripts/e2e.py`: health, setup, login, upload simples, chunked,
presigned, análise, log de job e mídia. É o teste que cobre regressões de
Kubernetes multi-nó.

## Credenciais de nuvem

O CI **não** usa credenciais reais. Validação em nuvem é local:

```bash
./scripts/cloud-setup.sh --cloud aws
./scripts/cloud-e2e.sh aws val
```

Os arquivos ficam em `.secrets/` (700/600, gitignored).

## Documentação

O workflow `docs.yml` roda `astro check`, `npm run build` (com validação de
links internos) e publica no GitHub Pages. O status de tradução é reportado como
aviso, sem bloquear.

## Próximos passos

- [Contribuindo](/development/contributing/)
- [Validação](/operations/validation/)
