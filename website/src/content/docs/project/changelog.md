---
title: Changelog
description: Mudanças notáveis por versão, no formato Keep a Changelog.
---

O histórico completo fica em
[`CHANGELOG.md`](https://github.com/pedromdev/openoju/blob/main/CHANGELOG.md).
O projeto segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e
[Semantic Versioning](https://semver.org/lang/pt-BR/).

## Não lançado

### Adicionado

- Documentação trilíngue (pt-BR, en, zh-CN) publicada no GitHub Pages.
- Provisionamento em Kubernetes: chart endurecido (PDB, NetworkPolicy,
  ServiceAccount com IRSA/Workload Identity, `helm test`) e presets `minimal`,
  `onprem`, `aws`, `gcp`, `azure` e `magalu`.
- Wizard `scripts/provision.py` (`init`, `doctor`, `render`, `plan`, `apply`,
  `destroy`).
- Stacks Terraform para AWS, GCP, Azure e Magalu Cloud.
- `scripts/e2e.py` e job `e2e` no CI com cluster `kind`.
- Postgres e MinIO opcionais como StatefulSets do chart.

### Alterado

- Produto renomeado para **OpenOju**; prefixo de ambiente `CAMERA_` → `OJU_`
  (**breaking change**).
- Cookies renomeados para `openoju_session`, `openoju_csrf` e
  `openoju_oidc_state`.
- API keys passam de `cam_<prefix>_<secret>` para `oju_<prefix>_<secret>`.
- Migrations rodam em Job de hook, não no start da API.
- Logs de job vão para o object storage quando `OJU_STORAGE_BACKEND=s3`.
- Upload multipart grava direto no bucket com backend S3.
- `OJU_RATE_LIMIT_BACKEND=postgres` compartilha a janela entre réplicas.
- Docker Compose documentado como ambiente de desenvolvimento local.

### Corrigido

- `/api/health` responde `degraded` em vez de entrar em restart loop quando o
  volume de mídia está indisponível.
- `boto3` não recebe credenciais vazias quando o acesso vem de IRSA/Workload
  Identity.
- Caminhos de mídia atualizados para o novo media root.
- `og:image` e `twitter:image` usam URL absoluta.

## Versões

As tags `v*` publicam a imagem em `ghcr.io/pedromdev/openoju`. Consulte o
arquivo completo para datas e detalhes.

## Próximos passos

- [Licença](/project/license/)
- [Contribuindo](/development/contributing/)
