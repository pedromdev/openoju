---
title: Marca
description: Nome, taglines, paleta, assets e limites culturais.
---

## Nome

**OpenOju** — `Open` (open-source, olho aberto) + `Ojú`, palavra iorubá para
**olhos, face, aquilo que observa**. O nome não é o nome de um orixá e não
representa práticas religiosas.

| Contexto | Forma |
|---|---|
| Produto, UI, títulos | `OpenOju` |
| Slug, pacote, imagem, path | `openoju` |
| Variáveis de ambiente | `OJU_` |
| Containers | `openoju-api`, `openoju-worker`, `openoju-dispatcher`, `openoju-maintenance` |

Repositório: `github.com/pedromdev/openoju`.
Imagem: `ghcr.io/pedromdev/openoju`.

## Taglines

- PT-BR: **Olhos abertos para o que a câmera viu.**
- EN: **Open eyes on what the camera saw.**

Descrição curta:

> Self-hosted, open-source review of motion events from security cameras.
> Multi-tenant, SSO, API keys, S3 storage and LGPD-ready audit.

## Limites culturais

- Não usar imagens rituais, colares, ferramentas de orixás ou símbolos sagrados.
- Não associar o produto a proteção espiritual ou metáforas religiosas.
- Manter o símbolo abstrato: lente geométrica, sem cílios ou íris detalhada.
- Em materiais públicos, incluir a nota:

> **Sobre o nome** — *Ojú* é uma palavra iorubá para “olhos” ou “face”. O nome é
> uma referência cultural à ideia de observação atenta, não uma referência a
> orixás ou a práticas religiosas.

## Paleta

| Token | Hex | Uso |
|---|---|---|
| Ink | `#0B1220` | fundo principal, fundo do ícone |
| Slate | `#1E293B` | superfícies, bordas |
| Emerald | `#34D399` | cor primária, anel da lente |
| Amber | `#FBBF24` | evento detectado |
| Mist | `#E2E8F0` | texto principal |

A documentação usa a mesma paleta nos temas claro e escuro.

## Assets

| Arquivo | Uso |
|---|---|
| `logo-mark.svg` | símbolo para fundos escuros |
| `logo-mark-light.svg` | símbolo para fundos claros |
| `logo-lockup.svg` | símbolo + wordmark |
| `logo-lockup-card.svg` | cartão para README e apresentações |
| `social-preview.png` | `og:image` e social preview |

Os assets ficam em `docs/assets/brand/` e `website/src/assets/brand/`.

## Tipografia

O wordmark usa Inter (ou a sans-serif do sistema). Não altere o espaçamento
entre símbolo e texto nem recoloque o wordmark dentro do anel.

## Próximos passos

- [Licença](/project/license/)
- [Changelog](/project/changelog/)
