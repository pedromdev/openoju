# Screenshots da documentação

Gera os prints usados em `website/public/screens/` a partir de uma demo
**isolada** e de mídia **sintética**.

## Regras

- Nunca use footage real de câmeras, dados de clientes ou o ambiente de
  produção. Todo vídeo vem de `ffmpeg lavfi` (cena escura + grade + OSD falso +
  retângulo em movimento).
- A demo usa projeto Compose `openoju-demo`, imagem `openoju:demo`, volumes
  `openoju-demo_*` e portas `8099`/`9099`. Nada do ambiente local ou de produção
  é montado.
- Credenciais ficam em `.env.demo` (600, gitignored) e são geradas por
  `demo_up.sh`.

## Fluxo

```bash
# 1. sobe a demo (gera .env.demo na primeira vez)
./scripts/screenshots/demo_up.sh

# 2. cria organização, perfis, clipes sintéticos e eventos revisados
python3 scripts/screenshots/seed.py

# 3. captura as telas com Playwright (Chrome do sistema)
cd scripts/screenshots && npm ci && node capture.mjs

# 4. derruba a demo e apaga os volumes
./scripts/screenshots/demo_down.sh
```

Ou, pela raiz:

```bash
make screens-up
make screens-seed
make screens-capture
make screens-down
```

## Saída

`website/public/screens/`:

| Arquivo | Página |
|---|---|
| `login.png` | quickstart |
| `videos-list.png` | vídeos |
| `videos-list-mobile.png` | vídeos |
| `video-detail.png` | eventos |
| `camera-profiles.png` | perfis |
| `administration.png` | administração |
| `administration-api-keys.png` | administração |
| `privacy-public.png` | privacidade/DSR |

Viewport 1440×900 (mobile 390×844) em `deviceScaleFactor: 2`, tema escuro e
`locale: pt-BR`. A interface ainda não tem tradução completa; as páginas EN/ZH
avisam que os prints mostram a UI em português.

## Revisão antes do commit

- [ ] nenhum frame de câmera real
- [ ] e-mails e nomes fictícios (`demo@openoju.dev`, `Ana Souza`, `Bruno Lima`)
- [ ] nenhum IP, hostname interno ou segredo visível
- [ ] imagens referenciadas no Markdown com legenda
