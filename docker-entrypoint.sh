#!/bin/sh
set -e

echo "=== [1/2] Executando migrações do banco com Alembic ==="
alembic upgrade head

echo "=== [2/2] Iniciando Uvicorn em modo produção ==="
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 2 \
    --proxy-headers \
    --forwarded-allow-ips='*'
