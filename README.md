# Gestão Motoca

Plataforma web e PWA para gestão financeira, controle de abastecimento, manutenção preventiva e metas para motoboys e entregadores de aplicativo.

Aplicação no ar: **[gestaomotoca.com.br](https://gestaomotoca.com.br)**

---

<p align="center">
  <img src="./docs/screenshots/tela_real_dashboard.png" alt="Dashboard Gestão Motoca" width="720" />
</p>

## Visão Geral

Entregadores autônomos frequentemente operam sem clareza do seu lucro líquido real por não calcularem custos invisíveis como depreciação, gasto de combustível por km e manutenções preventivas.

O **Gestão Motoca** foi desenvolvido com foco na agilidade mobile (para uso direto no suporte da moto durante o expediente):

- **Registro ágil de corridas:** Lançamento rápido de ganhos categorizados por aplicativo (iFood, Zé Delivery, Uber Flash, 99Moto, Particular, etc.).
- **Metas de faturamento:** Acompanhamento de metas diárias e mensais com barra de progresso.
- **Eficiência e combustível:** Cálculo automático de consumo médio (km/l) e custo por quilômetro rodado.
- **Alerta de manutenção preventiva:** Aviso visual inteligente para troca de óleo e revisões com base no hodômetro.
- **Cofres de reserva:** Separação de valores para despesas futuras (IPVA, manutenção pesada, emergências).
- **Relatórios:** Extrato e gráficos de faturamento com exportação para PDF e CSV.
- **Assinaturas PRO:** Integração com Stripe para planos mensais/anuais no cartão de crédito e cobrança avulsa via Pix.

## Tecnologias

- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, Pydantic v2
- **Frontend:** Vue 3 (Composition API), TypeScript, Pinia, Tailwind CSS, Vite (PWA)
- **Autenticação:** JWT e Google OAuth 2.0
- **Pagamentos:** Stripe (Checkout, Customer Portal e Webhooks com idempotência)
- **Testes:** Pytest (51 testes cobrindo autenticação, pagamentos e regras de negócio)
- **Containerização:** Docker e Docker Compose

## Estrutura do Projeto

```text
gestao-motoca/
├── app/                  # API FastAPI (routers, models, schemas, services)
├── frontend/             # SPA Vue 3 + TypeScript (PWA)
├── alembic/              # Migrações do banco de dados
├── tests/                # Suíte de testes automatizados com pytest
├── docs/                 # Documentação e capturas de tela
└── docker-compose.yml    # Orquestração local dos serviços
```

## Como Rodar Localmente

### 1. Clonar o repositório
```bash
git clone https://github.com/venturaj97/gestao-motoca.git
cd gestao-motoca
```

### 2. Configurar variáveis de ambiente
```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
```

### 3. Subir com Docker
```bash
docker compose up --build -d
```

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- Documentação interativa (Swagger): `http://localhost:8000/docs`

### Rodando sem Docker (Opcional)

**Backend:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Testes Automatizados

```bash
pytest -v
```

## Autor

**João Victor Ventura**  
- LinkedIn: [linkedin.com/in/joaoventura97](https://linkedin.com/in/joaoventura97)  
- GitHub: [@venturaj97](https://github.com/venturaj97)  
- WhatsApp / Telefone: [+55 (21) 98011-5136](https://wa.me/5521980115136)  
- E-mail: [contato@gestaomotoca.com.br](mailto:contato@gestaomotoca.com.br)  
- Projeto: [gestaomotoca.com.br](https://gestaomotoca.com.br)
