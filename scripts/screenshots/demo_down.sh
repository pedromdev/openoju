#!/usr/bin/env bash
# Derruba a demo de screenshots e apaga os volumes dela.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="$ROOT/.env.demo"

if [[ ! -f "$ENV_FILE" ]]; then
  echo ".env.demo não existe; nada para derrubar"
  exit 0
fi

docker compose -p openoju-demo --env-file "$ENV_FILE" \
  -f "$ROOT/compose.local.yml" -f "$ROOT/compose.demo.yml" \
  down -v
