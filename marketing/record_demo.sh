#!/bin/bash
set -e

DEVICE="ZF525NKW4L"

echo "Iniciando gravacao de 30s no aparelho $DEVICE..."
adb -s $DEVICE shell screenrecord --time-limit 30 --bit-rate 8000000 /sdcard/demo_gestao_motoca.mp4 &
REC_PID=$!

sleep 2

# 1. Scroll suave no Dashboard
echo "1. Mostrando dashboard..."
adb -s $DEVICE shell input swipe 600 1800 600 1100 500
sleep 2.5

# Scroll de volta ao topo
adb -s $DEVICE shell input swipe 600 1100 600 1800 400
sleep 1

# 2. Navegar para Histórico
echo "2. Acessando Histórico..."
adb -s $DEVICE shell input tap 370 2500
sleep 2

# 3. Acessar aba Relatórios
echo "3. Acessando Relatórios..."
adb -s $DEVICE shell input tap 720 440
sleep 2

# 4. Voltar para o mês anterior (Agosto '26) onde há lançamentos consolidados
echo "4. Selecionando Agosto/26 com dados consolidados..."
adb -s $DEVICE shell input tap 110 820
sleep 2.5

# 5. Rolar para mostrar comparativo diário
echo "5. Exibindo comparativo diário..."
adb -s $DEVICE shell input swipe 600 2000 600 1300 500
sleep 3

# 6. Navegar para Metas & Cofres
echo "6. Acessando Metas & Cofres..."
adb -s $DEVICE shell input tap 1050 2500
sleep 2.5

# 7. Navegar para Lançar
echo "7. Acessando tela de Lançamento..."
adb -s $DEVICE shell input tap 620 2500
sleep 2.5

# 8. Retornar ao Início
echo "8. Retornando ao Início..."
adb -s $DEVICE shell input tap 150 2500

echo "Aguardando finalizacao da gravacao..."
wait $REC_PID || true

echo "Gravacao concluida com sucesso!"
