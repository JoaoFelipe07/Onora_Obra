# Visão de Arquitetura

```
onora-obras/
├── backend/
│   ├── app/
│   │   ├── api/                # Endpoints HTTP e modelos de entrada/saída
│   │   ├── ai/                 # Utilitários de IA específicos do domínio (custos, cronograma, otimização)
│   │   ├── core/               # Configurações, segurança e middlewares comuns
│   │   ├── data_pipeline/      # Construtores e coletores de datasets
│   │   ├── integrations/       # Conectores para provedores externos (placeholders)
│   │   ├── models/             # Modelos SQLAlchemy e controle de sessão
│   │   ├── monitoring/         # Registro leve de métricas
│   │   └── services/           # Rotinas de inicialização (admin, seeds, etc.)
│   ├── main.py                 # Ponto de entrada FastAPI
│   ├── init_db.py              # Inicializador SQLite usado em testes locais
│   └── simple_server.py        # API mock mínima para prototipagem
├── docker-compose.yml          # Orquestra a stack demo (Postgres + API + frontend opcional)
├── init.sql                    # Script de bootstrap do Postgres com dados sintéticos
├── docs/                       # Este diretório – segurança, arquitetura e onboarding
└── .github/workflows/ci.yml    # Pipeline básico de lint/teste para backend e frontend
```

## Fluxo de Dados
1. **Ingestão** – Scripts em `app/data_pipeline` coletam ou geram datasets sintéticos.
2. **Processamento** – Utilitários de IA em `app/ai` transformam os dados em predições utilizadas pelos endpoints `/api/estimations` e `/api/analytics`.
3. **Persistência** – Modelos SQLAlchemy em `app/models` guardam projetos, estimativas e métricas operacionais no Postgres (Docker) ou SQLite (modo rápido local).
4. **Exposição** – Rotas FastAPI disponibilizam CRUD, dashboards e feedbacks protegidos pelos middlewares JWT definidos em `app/core/security.py` e `app/dependencies/auth.py`.

## Ambientes
- **Inicialização local** – Usa SQLite via `DATABASE_URL=sqlite:///./onora_demo.db`. Após instalar as dependências, execute `python backend/main.py`.
- **Demo com Docker** – Sobe Postgres com fixtures sintéticas do `init.sql`. Requer `.env` na raiz e `backend/.env` por serviço.

Atualize este documento sempre que novos serviços (frontend, workers, etc.) forem adicionados ao repositório.
