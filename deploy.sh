#!/bin/bash
set -e

echo "=========================================="
echo "🚀 INICIANDO DEPLOY DO GESTÃO MOTOCA"
echo "=========================================="

echo "📥 [1/4] Baixando atualizações do GitHub..."
git pull origin main

echo "🏗️ [2/4] Reconstruindo e reiniciando contêineres..."
docker compose -f docker-compose.prod.yml up -d --build

echo "🧹 [3/4] Limpando imagens Docker antigas/órfãs..."
docker image prune -f

echo "📊 [4/4] Status dos contêineres:"
docker compose -f docker-compose.prod.yml ps

echo "=========================================="
echo "✅ DEPLOY CONCLUÍDO COM SUCESSO!"
echo "🌐 Aplicação no ar: https://gestaomotoca.com.br"
echo "=========================================="
