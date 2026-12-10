---
title: Setup inicial
description: Crie a organização, o owner e os grupos padrão com o token de uso único.
---

O setup inicial é o único momento em que a aplicação aceita a criação de uma
organização sem sessão. Ele é protegido por `OJU_SETUP_TOKEN`, um token de uso
único definido no ambiente.

## Antes de começar

- `OJU_SETUP_TOKEN` definido (mínimo de 32 caracteres aleatórios em produção).
- `OJU_PUBLIC_BASE_URL` apontando para a URL pública real.
- TLS configurado: o cookie de sessão usa `Secure` por padrão
  (`OJU_COOKIE_SECURE=true`).

:::caution
Nunca reutilize um token de setup já consumido. Se precisar recriar a
instalação, gere outro token e reinicie a API.
:::

## Pela UI

Acesse `/setup` e informe:

| Campo | Observação |
|---|---|
| Token | Valor de `OJU_SETUP_TOKEN` |
| Organização | Nome exibido, ex.: `Acme Security` |
| Slug | Identificador da URL, ex.: `acme` |
| Owner | E-mail, senha e nome do primeiro administrador |

Ao concluir, a sessão do owner é criada automaticamente.

## Pela API

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/setup \
  -H 'Content-Type: application/json' \
  -d '{
    "token": "'"$OJU_SETUP_TOKEN"'",
    "organization_name": "Acme Security",
    "organization_slug": "acme",
    "owner_email": "owner@acme.example",
    "owner_password": "uma-senha-longa-e-unica",
    "owner_display_name": "Owner Acme"
  }'
```

Resposta `201` com a organização e o usuário criados.

## O que é criado

- organização e database lógico;
- usuário owner com senha Argon2id;
- grupos do sistema: `Owner`, `Admin`, `Operator`, `Viewer`;
- perfil de câmera `Default`;
- configurações de privacidade e retenção padrão.

## Grupos e permissões

Permissões são concedidas por grupos locais. Claims do IdP não concedem acesso.

| Grupo | Resumo |
|---|---|
| `Owner` | Controle total; não pode ser removido. |
| `Admin` | Administração completa, exceto remover o último owner. |
| `Operator` | Upload, análise, revisão, exclusão e perfis. |
| `Viewer` | Somente leitura. |

Grupos customizados podem combinar permissões granulares como
`videos.manage`, `events.review`, `api_keys.manage` e `audit.view`. Veja a lista
completa em [Administração](/user-guide/administration/).

## Primeiras tarefas

1. Crie um [perfil de câmera](/user-guide/camera-profiles/) com as máscaras da
   sua cena.
2. Convide membros e atribua grupos.
3. Crie uma [API key](/user-guide/administration/#api-keys) para ingestão por
   máquina.
4. Revise as [configurações de privacidade](/user-guide/privacy/) e a retenção.
5. Se for usar SSO, configure o [OIDC](/user-guide/administration/#sso-oidc).

## Break-glass

Se o IdP ficar indisponível, o login local do owner continua funcionando. O
owner pode criar outro usuário local com grupo `Owner` e usar esse acesso para
recuperar a operação. Revogue o acesso temporário depois.

## Solução de problemas

| Sintoma | Causa provável |
|---|---|
| `setup_required: false` | Setup já concluído; use login normal. |
| `401 invalid setup token` | Token incorreto ou já consumido. |
| `400 slug inválido` | Use letras minúsculas, números e hífen. |
| Redireciona para `/login` | Organização já existe. |
