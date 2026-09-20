---
name: Gestão Motoca
description: Cockpit de Telemetria Financeira e Gestão Operacional para Motoboys
colors:
  primary: "#d4ff00"
  primary-dim: "#b5db00"
  secondary: "#ff3b30"
  secondary-dim: "#d62828"
  accent-amber: "#f59e0b"
  neutral-bg: "#0a0a0c"
  neutral-surface: "#121215"
  neutral-surface-high: "#1a1a1f"
  neutral-surface-highest: "#24242a"
  outline: "#32323a"
  outline-subtle: "rgba(255, 255, 255, 0.08)"
  text-primary: "#f8f8fa"
  text-secondary: "#9e9ea8"
  text-muted: "#666672"
typography:
  display:
    fontFamily: "Chakra Petch, sans-serif"
    fontSize: "clamp(2rem, 5vw, 3rem)"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Chakra Petch, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.02em"
  title:
    fontFamily: "Chakra Petch, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0.01em"
  body:
    fontFamily: "DM Sans, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0"
  mono:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: "0.875rem"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0"
rounded:
  sm: "6px"
  md: "10px"
  lg: "14px"
  xl: "18px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#0a0a0c"
    rounded: "{rounded.md}"
    padding: "10px 18px"
  button-primary-hover:
    backgroundColor: "{colors.primary-dim}"
  button-secondary:
    backgroundColor: "{colors.neutral-surface-high}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.md}"
    padding: "10px 18px"
  card:
    backgroundColor: "{colors.neutral-surface}"
    rounded: "{rounded.lg}"
    padding: "16px"
---

# Design System: Cockpit de Telemetria Urbana

## Overview
O **Gestão Motoca** adota o universo visual de **Cockpit de Telemetria Urbana**. A interface é projetada como um painel de instrumentos automotivo de alta precisão: austera, funcional, de leitura instantânea sob sol escaldante ou na escuridão do tráfego noturno. 

Eliminamos expressamente toda estética genérica de IA (gradientes decorativos, bordas laterais coloridas, emojis soltos e cards flutuantes difusos) em favor de superfícies sólidas, tipografia mecânica com personalidade de corrida e alvos de toque generosos e ergonômicos.

## Colors
- **Superfície Base (Asfalto Noturno)**: `#0A0A0C` (fundo geral), `#121215` (cards e recipientes principais), `#1A1A1F` (contêineres elevados).
- **Acento Primário (Cyber Lime / Tacômetro)**: `#D4FF00` (alto contraste luminoso para ações críticas, saldos positivos e KPIs essenciais).
- **Alerta / Despesa (Vermelho Conta-Giros)**: `#FF3B30` (registro de despesas, manutenções críticas e revisões vencidas).
- **Combustível / Destaque (Âmbar Mecânico)**: `#F59E0B` (abastecimentos, revisões preventivas e planos).
- **Bordas & Linhas Táticas**: `rgba(255, 255, 255, 0.08)` e `#32323A`. Nunca usar halos coloridos ou bordas neon.

## Typography
- **Headings, Odômetro, Rótulos e KPIs**: **Chakra Petch** (Google Fonts). Cortes chanfrados e angulares de mostradores digitais e instrumentos de moto.
- **Corpo e Suporte**: **DM Sans** (Google Fonts). Clareza neutra, ótima legibilidade em densidade de tela móvel.
- **Valores Monetários e Métricas Numéricas**: Números em fonte com números tabulares e proporção mecânica, evitando saltos visuais.

## Layout
- **Mobile-first**: Alvos de toque com altura mínima de 44px para operação com dedos ou luvas de motociclista.
- **Densidade Funcional**: Agrupamentos nítidos de dados. O topo da tela responde em 1 segundo: *Quanto lucrei hoje? Quantos KM rodei? Qual o próximo alerta?*
- **Grid Responsivo**: Coluna única fluida no celular; painel em 2 colunas no desktop com barra lateral de instrumentos compacta.

## Elevation & Depth
- Profundidade criada por **tonal layering** (camadas tonais de cinza grafite: `#0A0A0C` -> `#121215` -> `#1A1A1F`), e não por sombras difusas coloridas.
- Sombras são restritas a sobreposições de menu e modais (`0 8px 24px rgba(0, 0, 0, 0.5)`).

## Shapes
- Raios de borda uniformes: `10px` para botões e inputs; `14px` a `18px` para módulos e painéis principais.
- Bordas de 1px nítidas (`border border-white/[0.08]`).

## Components
- **Botão Primário**: Fundo `#D4FF00`, texto `#0A0A0C` em peso 800, sem gradiente, cantos `10px`, efeito ativo instantâneo `active:scale-[0.98]`.
- **Cards de Métricas**: Painéis sólidos escuros com cabeçalho compacto, valor monetário imponente e rótulo claro.
- **Ícones**: Exclusivamente **Material Symbols Outlined** com espessura uniforme (`wght 400`), nunca emojis soltos.

## Do's and Don'ts

### ✅ Do's (Práticas Obrigatórias)
- Use alto contraste: texto branco puro (`#F8F8FA`) ou grafite claro (`#9E9EA8`) sobre o fundo escuro.
- Mantenha valores de ganhos e gastos com formatação monetária brasileira clara (`R$ 0,00`).
- Rotule botões pelo verbo da ação direta (`Registrar Abastecimento`, `Atualizar KM`, `Lançar Ganho`).
- Trate o espaço como ferramenta de legibilidade: separe blocos com respiro generoso.

### ❌ Don'ts (Bans Absolutos Anti-IA)
- **NUNCA** use `border-l-2` ou `border-l-4` coloridas em listas ou cards (o maior vício de IA).
- **NUNCA** use gradiente de cores em texto (`bg-clip-text text-transparent`).
- **NUNCA** use emojis (⭐, 🎁, 🚀, 💡, 🚨) soltos no corpo do layout para substituir ícones reais.
- **NUNCA** use sombras coloridas difusas ou zero-offset halos (`box-shadow: 0 0 15px rgba(amber, 0.5)`).
- **NUNCA** empilhe kickers minúsculos sobre todos os títulos do app.
- **NUNCA** use animações de "bounce" (`animate-bounce`).
