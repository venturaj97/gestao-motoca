# 📋 Memória de Trabalho — Gestão Motoca

**Data:** 07 de Setembro de 2026  
**Objetivo do Documento:** Registrar todo o histórico recente de conversas, diagnósticos, correções realizadas, auditorias via ADB e o plano detalhado para retomada da implementação no próximo dia.

---

## 1. 📌 Resumo das Solicitações e Histórico de Conversas

Durante os testes práticos do usuário acessando a aplicação diretamente pelo smartphone, foram identificados e reportados os seguintes pontos críticos:

1. **Botão de WhatsApp Flutuante Inconveniente:**
   - Havia um botão de suporte flutuando sobre a tela, atrapalhando a visualização e os toques nos botões do app.
   - *Decisão:* Remover o botão flutuante e centralizar o suporte no ícone do cabeçalho (`ModalSuporte`) e na aba **Suporte** dentro de **Configurações**.

2. **Detecção e Instalação do PWA:**
   - Ao acessar pelo celular, não havia indicação ou convite para instalar o PWA na tela inicial.
   - O usuário questionou como o sistema lida com diferentes dispositivos (ex: usuário João no Android 1 vs. Android 2).
   - *Esclarecimento Técnico:* O PWA é registrado pelo navegador do dispositivo (armazenamento local / evento `beforeinstallprompt`), não pela conta no banco de dados. Cada aparelho onde o usuário acessar poderá instalar seu próprio atalho standalone.

3. **Validação de Seleção de Datas Futuras:**
   - O seletor de data permitia escolher dias à frente do dia atual, o que não faz sentido para lançamentos operacionais de despesas/ganhos diários de motoboys.
   - *Correção:* Aplicada trava de data máxima (`max="hoje"` e `:disable-future="true"`).

4. **Comportamento Indesejado de Seleção de Texto ao Clicar:**
   - Ao navegar e tocar em botões ou textos na interface pelo celular, o navegador acionava seleção azul de texto e pesquisa automática.
   - *Correção:* Aplicação de `user-select: none` nas áreas interativas e globais do mobile.

5. **Auditoria Geral via ADB no Android Físico:**
   - Foi conectado um smartphone Android Samsung Galaxy A15 (`RX8X100V29K`) via cabo USB.
   - Solicitada inspeção completa de UX: sobreposição de banners (Paywall Free vs PRO), comportamento de headers e footers fixos, rolagem e responsividade.

6. **Implementação de Conformidade Legal (LGPD & Termos de Uso):**
   - Necessidade de atender a legislação brasileira e exigências do Mercado Pago para processamento de Pix/assinaturas.
   - Criação de **Termos de Uso** e **Política de Privacidade** de forma direta e sem fricção (método KISS).
   - Inclusão dos links nos rodapés de Login, Cadastro, Modal do Plano PRO e na tela de Configurações.

7. **Refinamento Estético dos Termos em Configurações:**
   - O usuário achou o card inicial grande demais e solicitou que os termos fossem exibidos de maneira bem mais discreta, em linha única com fonte pequena (`text-[10px]`).
   - Foi verificado e ajustado o espaçamento para que a barra de navegação inferior fixa (`.bottom-nav`) não sobrepusesse os termos ou os botões de atendimento.

---

## 2. 🛠️ O Que Foi Implementado e Corrigido (Detalhamento)

### A. PWA & Experiência Mobile
- Configuração do **Vite PWA** (`vite-plugin-pwa`) no `vite.config.ts`.
- Geração do manifesto web com configurações de `display: standalone`, `theme-color`, orientação e metadados específicos para iOS/Android.
- Implementação de captura do evento nativo `beforeinstallprompt` para exibir botão/card de instalação quando elegível.

### B. Correções de Usabilidade & UX
- **Data Futura Bloqueada:** Atualizado componente de data (`AppDateInput.vue` / inputs em `InicioView.vue`, `LancamentoModal.vue` e `ConfiguracoesView.vue`) garantindo que `max` seja sempre a data atual (`hojeIso`).
- **Prevenção de Seleção Acidental:** Ajustadas classes utilitárias e estilos globais com `select-none` nos cards, listas e botões de ação rápida.
- **Suporte Centralizado:** Remoção de overlays flutuantes intrusivos; integração limpa do WhatsApp e E-mail dentro de `ModalSuporte.vue` e na aba `SUPORTE` de `ConfiguracoesView.vue`.

### C. Auditoria Mobile via ADB
- Conexão configurada:
  ```bash
  adb reverse tcp:5173 tcp:5173
  adb reverse tcp:8000 tcp:8000
  ```
- Auditoria de ponta a ponta com extração de prints de todas as telas (`docs/screenshots/` e `docs/mobile_audit/`).
- O `.gitignore` foi atualizado para ignorar a pasta `docs/`, garantindo que capturas e relatórios pesados não poluam o repositório git.

### D. Compliance Legal & LGPD
- **Páginas Criadas:**
  - `frontend/src/views/TermosView.vue` (Rota: `/termos`): Cobertura sobre escopo de uso, assinatura PRO, cancelamento, responsabilidade sobre multas/acidentes e dados de telemetria.
  - `frontend/src/views/PrivacidadeView.vue` (Rota: `/privacidade`): Cobertura completa sobre conformidade com a LGPD (Lei nº 13.709/2018), tipos de dados coletados (telemetria da moto, finanças, contato), finalidade e direitos do titular.
- **Links de Acesso:**
  - Telas de **Login** (`LoginView.vue`) e **Cadastro** (`RegisterView.vue`).
  - **Modal de Assinatura do Plano PRO** (`ModalAssinaturaPro.vue`).
  - **Modal de Suporte Geral** (`ModalSuporte.vue`).
  - **Aba de Suporte em Configurações** (`ConfiguracoesView.vue`): Rodapé minimalista com:
    ```html
    <div class="pt-4 pb-6 border-t border-outline-variant/15 text-center text-[10px] font-label text-on-surface-variant/60">
      <div class="flex flex-wrap items-center justify-center gap-3">
        <span>© 2026 Gestão Motoca</span>
        <span class="opacity-30">•</span>
        <router-link to="/termos" class="hover:text-primary-container underline transition-colors">Termos de Uso</router-link>
        <span class="opacity-30">•</span>
        <router-link to="/privacidade" class="hover:text-primary-container underline transition-colors">Privacidade (LGPD)</router-link>
      </div>
    </div>
    ```
- **Ajuste de Padding Bottom Anti-Sobreposição:**
  - A barra inferior fixa (`.bottom-nav`, `h-20` / 5rem, `z-index: 50`) necessita de folga no conteúdo com rolagem.
  - O elemento `<main>` de `ConfiguracoesView.vue` foi configurado com `pb-36 lg:pb-12`, eliminando qualquer sobreposição.

---

## 3. 🔍 Status Atual do Sistema

- **Frontend:** Vue 3 + TypeScript + Vite + Tailwind CSS / Vanilla CSS.
  - Comando de checagem: `npm run build` (`vue-tsc -b && vite build`) rodando sem erros.
  - Dev server rodando localmente na porta 5173.
- **Backend:** FastAPI + SQLAlchemy + Alembic + SQLite/PostgreSQL.
  - Rodando localmente na porta 8000.
- **Dispositivo de Teste:** Samsung Galaxy A15 (`RX8X100V29K`) via ADB com espelhamento de portas ativo.

### E. Parte C — Implementações de Alto Valor & Experiência do Piloto

1. **Intervalo de Troca de Óleo Configurável (Aba Moto):**
   - **Banco & Backend:**
     - Adicionado campo `intervalo_troca_oleo_km` (Integer, default=1500) em `app/models/moto_usuario.py`.
     - Migration Alembic executada com sucesso: `0014_intervalo_troca_oleo_moto.py`.
     - Schemas atualizados em `app/schemas/moto.py` (`MotoUsuarioResposta`, `MotoUsuarioAtualizar`).
     - Cálculo preventivo de `proximo_km` e previsão de troca em `app/services/moto_service.py` agora respeitam dinamicamente a quilometragem definida pelo usuário para cada modelo (ex: 1.000 km para scooters/Fan 125 até 6.000 km para CB/MT/Fazer).
   - **Interface:**
     - Card da moto em `ConfiguracoesView.vue` exibe a configuração ativa: `TROCA DE ÓLEO: A cada X.XXX KM`.
     - No modal de edição, adicionados botões táteis rápidos com 1 toque: `1.000 KM`, `1.500 KM`, `2.000 KM`, `3.000 KM`, `5.000 KM` e campo para valor customizado.

2. **Detalhamento Rápido de Ganhos por Aplicativo / Plataforma:**
   - **Categorias Base:** Enriquecida lista de categorias padrão com: `iFood`, `Uber Moto`, `99Moto`, `Rappi`, `Zé Delivery`, `Particular`, `Passageiro`.
   - **Seleção Tátil em `LancarView.vue`:**
     - Barra horizontal deslizante com chips com ícones (`🍔 iFood`, `🚗 Uber Moto`, `🟡 99Moto`, `🛵 Rappi`, `🍺 Zé Delivery`, `👤 Particular`, `👥 Passageiro`).
     - Ao tocar no chip do app, a categoria é selecionada instantaneamente, permitindo salvar o ganho em menos de 2 segundos sem digitação desnecessária.

3. **Exportação de Extrato em PDF com Logotipo Oficial e CSV/Excel:**
   - **Instalação:** `jspdf` e `jspdf-autotable` configurados com importação dinâmica sob demanda (`await import(...)`), não pesando o carregamento inicial do PWA.
   - **Logotipo Oficial:** Vetorizado em alta resolução em `frontend/src/utils/logo_base64.ts` e renderizado no cabeçalho executivo do PDF.
   - **Exportação CSV/Excel (`frontend/src/utils/extrato_csv.ts`):** Formato universal com BOM UTF-8 (`\uFEFF`) e padrão monetário brasileiro para abertura limpa no Microsoft Excel, LibreOffice e Google Planilhas.
   - **Exportação PDF (`frontend/src/utils/extrato_pdf.ts`):** Relatório oficial para comprovação de renda (financiamento, bancos digitais, MEI) contendo dados do piloto, moto, cards com resumo (Total Ganhos, Despesas e Lucro Líquido Real) e tabela detalhada zebrada com numeração de páginas.
   - **Controle de Acesso PRO:** Botões integrados no topo da lista de lançamentos em `HistoricoView.vue`; usuários do Plano Free são convidados a assinar o PRO ao clicar.

4. **Guia de Primeiro Acesso (Onboarding 100% Gratuito & Sem Fricção):**
   - Criado componente `frontend/src/components/GuiaPrimeiroAcesso.vue` exibido no topo da tela inicial (`DashboardView.vue`).
   - Apresenta checklist fluido com as 3 etapas operacionais essenciais (Opção A):
     1. **Cadastrar sua Moto** (Vinculação com odômetro inicial)
     2. **Registrar 1º Lançamento** (Corrida ou gasto pelo `/lancar` em menos de 2s)
     3. **Acompanhar no Histórico** (Visualização do saldo líquido e médias em `/historico`)
   - **Decisão Estratégica de Produto:** O antigo passo de Metas (que exigia Plano PRO) foi substituído para evitar bloqueios/paywalls precoces logo no onboarding inicial, permitindo ao novo motoboy experimentar o valor essencial do app livremente antes de decidir assinar.
   - Barra de progresso percentual calculada em tempo real com base no estado real do usuário.
   - Botão de dispensa com persistência no `localStorage`.

---

## 3. 🔍 Status Atual do Sistema

- **Frontend:** Vue 3 + TypeScript + Vite + Tailwind CSS.
  - Comando de checagem: `npm run build` (`vue-tsc -b && vite build`) passando 100% com 0 erros.
  - Dev server rodando localmente na porta 5173.
- **Backend:** FastAPI + SQLAlchemy + Alembic + PostgreSQL / SQLite.
  - 39 testes automatizados executados via `pytest` com 100% de aprovação (incluindo a suíte `tests/test_parte_c_oleo_e_pro.py` cobrindo intervalos de troca de óleo, cálculos preventivos de quilometragem e diferenciação de permissões Free vs PRO).
  - Servidor rodando localmente na porta 8000.
- **Testes E2E (Playwright):**
  - Suíte `tests/test_e2e_parte_c.py` executando com 100% de aprovação no navegador automatizado: validação dos bloqueios e badges PRO no Histórico, acionamento do modal Paywall PRO, preenchimento ágil com chips de aplicativos no Lançamento e validação de configurações da moto.
- **Dispositivo Físico de Teste (Android Real):**
  - Samsung Galaxy A15 (`RX8X100V29K`) via ADB com espelhamento de portas ativo (`5173` e `8000`).
  - Automação ao vivo executada com sucesso via Chrome DevTools Protocol (`scripts/automate_android_cdp.py`), com capturas em tela real salvas em `docs/screenshots/`:
    - `android_free_01_dashboard.png` / `android_free_02_oleo_callout_pro.png`: Card de troca de óleo exclusivo PRO no Dashboard Free.
    - `android_free_03_historico.png` / `android_free_04_paywall_exportar_pro.png`: Modal Paywall PRO aberto ao tocar em Exportar PDF/CSV.
    - `android_free_05_lancar_chips.png` / `android_free_06_lancar_ifood.png`: Chips táteis de aplicativos no Lançamento de Ganhos.
    - `android_free_07_config_moto.png`: Indicador `🔒 Notificações exclusivas PRO` no plano Free e `🟢 Notificações ativas no PRO` no plano PRO.

---

## 4. 🚀 Próximos Passos (Conforme Planejamento de Produto)

Finalizada a **Parte C** com sucesso e validação integral no Android físico. As próximas fases sugeridas são:

### 🎯 Fase 3: Retenção & Conversão Comercial
1. **Homologação e Testes de Webhook do Mercado Pago:**
   - Simulação de notificações do gateway para garantir ativação instantânea do status PRO após confirmação do Pix/Cartão.
2. **Alertas Preventivos Adicionais de Manutenção:**
   - Avaliar inclusão de telemetria para Kit Relação, Pneus e Pastilhas de Freio se houver demanda dos pilotos.

---

*Arquivo atualizado após a conclusão e validação integral da Parte C com testes unitários, Playwright e auditoria via ADB no Android conectado.*

