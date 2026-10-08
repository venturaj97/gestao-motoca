# 🏍️ Gestão Motoca

> **SaaS de gestão financeira, operacional e inteligência de custos em tempo real para motoboys e entregadores de aplicativo no Brasil.**

<p align="center">
  <a href="https://gestaomotoca.com.br" target="_blank">
    <img src="https://img.shields.io/badge/🚀_Status-Em_Produção-00E676?style=for-the-badge&logo=rocket" alt="Em Produção" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Vue.js_3-TypeScript-4FC08D?style=for-the-badge&logo=vue.js&logoColor=white" alt="Vue 3" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Stripe-Payments_%26_Pix-635BFF?style=for-the-badge&logo=stripe&logoColor=white" alt="Stripe" />
  <img src="https://img.shields.io/badge/PWA-Installable-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white" alt="PWA" />
</p>

<p align="center">
  🌐 <strong>Aplicação oficial em produção:</strong> <a href="https://gestaomotoca.com.br">https://gestaomotoca.com.br</a>
</p>

---

## 📌 Sobre o Projeto

No Brasil, centenas de milhares de entregadores de aplicativo movimentam bilhões de reais diariamente, porém a maioria opera no escuro financeiro: faturam no dia a dia, mas não calculam os **custos invisíveis** — depreciação do veículo, consumo real por quilômetro rodado, manutenção preventiva e despesas operacionais.

O **Gestão Motoca** nasceu para solucionar essa dor real de mercado. É uma plataforma completa focada na rotina ágil do motoboy no trânsito, permitindo registrar ganhos em segundos, antecipar revisões mecânicas, separar reservas financeiras em cofres inteligentes e visualizar o **lucro líquido real** do seu trabalho.

---

## 📸 Demonstração Visual (Aplicação Real em Produção)

<div align="center">

| **Dashboard Operacional** | **Lançamento Rápido em 1 Toque** |
|:---:|:---:|
| ![Dashboard](docs/screenshots/tela_real_dashboard.png) | ![Lançamento](docs/screenshots/tela_real_lancar.png) |

| **Metas Financeiras & Alertas** | **Extrato & Histórico Inteligente** |
|:---:|:---:|
| ![Metas](docs/screenshots/tela_real_metas.png) | ![Extrato](docs/screenshots/tela_real_historico_extrato.png) |

| **Relatórios de Lucro & App Campeão** | **Configurações, Veículo & Plano PRO** |
|:---:|:---:|
| ![Relatórios](docs/screenshots/tela_real_relatorios.png) | ![Configurações](docs/screenshots/tela_real_configuracoes.png) |

</div>

---

## ⚡ Principais Funcionalidades

### 💼 Operação & Finanças do Entregador
* **Dashboard em Tempo Real:** Resumo consolidado do dia e do mês, saldo líquido, km rodados, consumo médio e alertas mecânicos em destaque.
* **Lançamento Rápido (Mobile-First):** Interface desenhada para uso em suporte de moto, permitindo lançar corridas, abastecimentos e despesas com poucos toques e sem digitação desnecessária.
* **Inteligência de Aplicativos ("App Campeão"):** Métricas comparativas que revelam qual plataforma dá maior retorno por hora e por KM (iFood, Zé Delivery, Uber Flash, Rappi, 99Moto, Lalamove, Particular, etc.).
* **Controle de Abastecimento & Custo por KM:** Cálculo automático de eficiência (KM/L) e custo real de combustível por quilômetro percorrido.
* **Alerta Preditivo de Troca de Óleo:** Notificação visual inteligente que antecipa o desgaste e calcula a quilometragem exata para a próxima revisão.
* **Cofres Financeiros:** Criação de reservas virtuais para IPVA, manutenção pesada, pneus e emergências.
* **Metas de Faturamento & Teto de Gastos:** Metas diárias/semanais com barra de progresso e alertas de saturação.
* **Exportação Profissional:** Geração de extratos detalhados em **PDF e CSV** client-side sem onerar o servidor.

### 💳 Infraestrutura de Assinaturas (SaaS PRO)
* **Cobrança Recorrente & Avulsa via Stripe:** Suporte a planos mensais e anuais no Cartão de Crédito com renovação automática.
* **Pagamento Instantâneo via Pix:** Cobrança avulsa com liberação instantânea de vigência mensal ou anual.
* **Stripe Customer Portal:** Gerenciamento de faturas, troca de cartão e cancelamento de assinatura self-service.
* **Idempotência & Webhooks:** Arquitetura à prova de falhas com registro transacional auditável e tratamento robusto de webhooks.

---

## 🛠️ Stack Tecnológica & Arquitetura

O projeto foi construído seguindo princípios de **Clean Architecture**, **Separação de Responsabilidades** e padrões das **12-Factor Apps**:

### Backend
* **Python 3.12** com **FastAPI** (alta performance assíncrona com ASGI).
* **SQLAlchemy 2.0** com sessões tipadas e queries otimizadas.
* **Alembic** para versionamento e migrações contínuas de schema do banco.
* **Pydantic v2** para validação rigorosa de payloads de entrada/saída.
* **Autenticação Segura:** JWT (JSON Web Tokens) com Refresh Tokens, expiração configurável e suporte a **Google OAuth 2.0**.
* **Integração com WDAPI:** Consulta em tempo real de especificações de veículos por placa.
* **Stripe SDK oficial:** Tratamento completo de exceções, customer lookup resiliente e checkout embutido.

### Frontend
* **Vue 3** utilizando **Composition API** (`<script setup>`).
* **TypeScript** em modo estrito em toda a base de componentes e modelos.
* **Pinia** para gerenciamento de estado global reativo.
* **Tailwind CSS** com design system escuro customizado (alto contraste e excelente legibilidade sob luz solar).
* **PWA (Progressive Web App):** Service Worker com cache inteligente, manifesto web e instalação nativa no Android e iOS.
* **Vite** para compilação instantânea e tree-shaking otimizado.

### Qualidade & Infraestrutura
* **Pytest (50+ testes automatizados):** Cobertura abrangente de rotas HTTP, regras de negócios financeiras, autenticação e idempotência de pagamentos.
* **Docker & Docker Compose:** Empacotamento em containers multi-stage com servidor de produção leve em Nginx e Uvicorn.

---

## 📂 Estrutura do Repositório

```text
gestao-motoca/
├── app/                        # Backend FastAPI
│   ├── core/                   # Configurações de ambiente, segurança e e-mail
│   ├── database/               # Conexão de banco e sessão do SQLAlchemy
│   ├── models/                 # Modelos ORM relacionais
│   ├── routers/                # Endpoints e rotas da API REST
│   ├── schemas/                # Schemas de validação e serialização Pydantic
│   └── services/               # Regras de negócio desacopladas
├── frontend/                   # Frontend Vue 3 + TypeScript
│   ├── src/
│   │   ├── api/                # Clientes HTTP e serviços de comunicação
│   │   ├── components/         # Componentes reutilizáveis da interface
│   │   ├── stores/             # Gerenciamento de estado com Pinia
│   │   ├── views/              # Telas e rotas da aplicação
│   │   └── style.css           # Design tokens e temas Tailwind
│   └── vite.config.ts          # Configuração Vite e PWA
├── alembic/                    # Histórico e scripts de migração do banco
├── docs/                       # Documentação técnica e capturas de tela
│   ├── DOCUMENTACAO.md         # Mapeamento funcional detalhado
│   ├── MAPEAMENTO.md           # Modelagem de dados e diagramas
│   └── screenshots/            # Imagens reais da aplicação
├── tests/                      # Bateria de testes automatizados com Pytest
├── docker-compose.yml          # Orquestração de containers local
├── Dockerfile                  # Container multi-stage da API
├── .env.example                # Template seguro de variáveis locais
└── .env.prod.example           # Template seguro de variáveis de produção
```

---

## 🚀 Como Executar Localmente

### Pré-requisitos
* [Docker](https://www.docker.com/) e [Docker Compose](https://docs.docker.com/compose/) instalados.
* [Node.js](https://nodejs.org/) (versão 18+) para desenvolvimento frontend local.

### 1. Clonar o repositório
```bash
git clone https://github.com/venturaj97/gestao-motoca.git
cd gestao-motoca
```

### 2. Configurar variáveis de ambiente
Copie os arquivos de exemplo para inicializar o ambiente local:
```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
```

### 3. Subir backend e banco de dados via Docker
```bash
docker compose up --build -d
```
O banco PostgreSQL será provisionado e a API executará automaticamente as migrações do Alembic.

### 4. Executar o Frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Acessos locais
* **Aplicação Web:** `http://localhost:5173`
* **API Backend:** `http://localhost:8000`
* **Documentação Interativa (Swagger/OpenAPI):** `http://localhost:8000/docs`

---

## 🧪 Execução de Testes Automatizados

Para rodar toda a suíte de testes do backend:

```bash
# Executar todos os testes com relatório detalhado
pytest -v
```

---

## 👤 Autor

**João Victor Ventura**
* **Site Oficial do Produto:** [gestaomotoca.com.br](https://gestaomotoca.com.br)
* **GitHub:** [@venturaj97](https://github.com/venturaj97)
* **E-mail:** [contato@gestaomotoca.com.br](mailto:contato@gestaomotoca.com.br)

---

## 📄 Licença

Este projeto está sob a licença [MIT](LICENSE).
