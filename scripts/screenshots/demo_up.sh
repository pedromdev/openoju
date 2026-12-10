#!/usr/bin/env bash
# Sobe a demo isolada usada para gerar os screenshots da documentação.
#
# - projeto Compose `openoju-demo` e imagem `openoju:demo`;
# - volumes nomeados próprios (nada do ambiente real é montado);
# - portas padrão 8099 (API) e 9099 (MinIO);
# - mídia sempre sintética (scripts/make_sample.sh / ffmpeg lavfi).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="$ROOT/.env.demo"
API_PORT="${OJU_DEMO_API_PORT:-8099}"
MINIO_PORT="${OJU_DEMO_MINIO_PORT:-9099}"

random() {
  python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
}

if [[ ! -f "$ENV_FILE" ]]; then
  umask 077
  ACCESS_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(10))')"
  SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
  DB_PASSWORD="$(random)"
  SECRET="$(random)"
  FERNET="$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"
  SETUP_TOKEN="$(random)"
  OWNER_PASSWORD="$(random)"

  cat > "$ENV_FILE" <<EOF
# Gerado por scripts/screenshots/demo_up.sh — não versionar.
OJU_LOCAL_API_PORT=$API_PORT
OJU_LOCAL_MINIO_PORT=$MINIO_PORT

OJU_POSTGRES_PASSWORD=$DB_PASSWORD
OJU_DATABASE_URL=postgresql+psycopg://openoju:$DB_PASSWORD@postgres:5432/openoju

OJU_SESSION_COOKIE=openoju_session
OJU_SESSION_TTL_HOURS=720
OJU_COOKIE_SECURE=false
OJU_CSRF_ENABLED=true
OJU_SETUP_TOKEN=$SETUP_TOKEN
OJU_SECRET_KEY=$SECRET
OJU_FERNET_KEY=$FERNET

OJU_PUBLIC_BASE_URL=http://localhost:$API_PORT
OJU_FRONTEND_BASE_URL=http://localhost:$API_PORT
OJU_CORS_ORIGINS=http://localhost:$API_PORT,http://127.0.0.1:$API_PORT

OJU_STORAGE_BACKEND=s3
OJU_S3_ENDPOINT=http://localhost:$MINIO_PORT
OJU_S3_INTERNAL_ENDPOINT=http://minio:9000
OJU_S3_BUCKET=openoju
OJU_S3_CREATE_BUCKET=true
OJU_S3_ACCESS_KEY=$ACCESS_KEY
OJU_S3_SECRET_KEY=$SECRET_KEY
OJU_S3_REGION=us-east-1
OJU_S3_PART_SIZE=16777216

OJU_ENABLE_VAAPI=false
OJU_WATCH_ORG_SLUG=
OJU_WATCH_DIR=/media/inbox

OJU_OIDC_ENABLED=false
OJU_RATE_LIMIT_BACKEND=memory

# Usadas apenas pelo seed de screenshots.
OJU_DEMO_ORG_NAME="OpenOju Demo"
OJU_DEMO_ORG_SLUG=demo
OJU_DEMO_OWNER_EMAIL=demo@openoju.dev
OJU_DEMO_OWNER_NAME="Demo Owner"
OJU_DEMO_OWNER_PASSWORD=$OWNER_PASSWORD
EOF
  chmod 600 "$ENV_FILE"
  echo "criado $ENV_FILE (600)"
fi

# shellcheck disable=SC1090
set -a; source "$ENV_FILE"; set +a

docker compose -p openoju-demo --env-file "$ENV_FILE" \
  -f "$ROOT/compose.local.yml" -f "$ROOT/compose.demo.yml" \
  up -d --build

echo "aguardando API em http://127.0.0.1:$API_PORT ..."
for _ in $(seq 1 80); do
  if curl -fsS "http://127.0.0.1:$API_PORT/api/health" >/dev/null 2>&1; then
    echo "API pronta"
    echo "setup token: $OJU_SETUP_TOKEN"
    echo "owner: $OJU_DEMO_OWNER_EMAIL"
    exit 0
  fi
  sleep 3
done

echo "API não respondeu a tempo" >&2
docker compose -p openoju-demo --env-file "$ENV_FILE" \
  -f "$ROOT/compose.local.yml" -f "$ROOT/compose.demo.yml" logs --tail=80 api >&2
exit 1
