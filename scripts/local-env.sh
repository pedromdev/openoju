#!/usr/bin/env bash
# Gera .env.local para o Compose autocontido.
#
# Nada é montado do host: os dados ficam nos volumes Docker do compose.local.yml.
# O arquivo é criado com permissão 600 e nunca deve ser versionado.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT/.env.local"

umask 077

if [[ -f "$ENV_FILE" ]]; then
  echo "  mantendo $ENV_FILE (apague para regenerar)"
  chmod 600 "$ENV_FILE"
  exit 0
fi

API_PORT="${OJU_LOCAL_API_PORT:-8000}"
MINIO_PORT="${OJU_LOCAL_MINIO_PORT:-9000}"

random() {
  python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
}

ACCESS_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(10))')"
SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
DB_PASSWORD="$(random)"
SECRET="$(random)"
FERNET="$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"
SETUP_TOKEN="$(random)"

cat > "$ENV_FILE" <<EOF
# Gerado por scripts/local-env.sh — não versionar.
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
EOF

chmod 600 "$ENV_FILE"
echo "  criado $ENV_FILE (600)"
echo "  API:   http://localhost:$API_PORT"
echo "  MinIO: http://localhost:$MINIO_PORT"
