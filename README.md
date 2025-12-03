# 🚧 Onora Obras - IA para Construção Civil Rodoviária

Sistema completo de Inteligência Artificial para auxiliar empresas de construção civil rodoviária na gestão inteligente de projetos, estimativas de custos, análise preditiva e otimização de recursos.

> ⚠️ Todo o conteúdo e todas as credenciais neste repositório são fictícios e servem apenas para demonstrações públicas.

![Tela de login da plataforma Onora Obras](docs/assets/login-preview.jpg)

![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-18.2-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)

## 🎯 Funcionalidades Principais

### 🏗️ Gestão Inteligente de Projetos
- **Acompanhamento em tempo real** de obras rodoviárias
- **Dashboard interativo** com métricas e KPIs
- **Controle de cronogramas** e milestones
- **Relatórios de progresso** automatizados

### 💰 Estimativa Automatizada de Custos
- **IA para predição de custos** de materiais
- **Análise regional** de preços
- **Fatores de economia de escala**
- **Integração com base histórica** de preços

### 📊 Análise Preditiva
- **Predição de cronogramas** com IA
- **Identificação de riscos** e gargalos
- **Otimização de recursos** e equipamentos
- **Análise de impacto climático**

### 🚜 Gestão de Equipamentos
- **Controle de disponibilidade** e utilização
- **Otimização de alocação** com algoritmos genéticos
- **Manutenção preditiva**
- **Análise de eficiência**

## 🏗️ Arquitetura do Sistema

```
onora-obras/
├── backend/                 # API FastAPI + IA
│   ├── app/
│   │   ├── api/            # Endpoints REST
│   │   ├── models/         # Modelos de dados
│   │   ├── ai/             # Módulos de IA/ML
│   │   └── services/       # Lógica de negócio
│   └── requirements.txt
├── frontend/               # Interface React
│   ├── src/
│   │   ├── components/     # Componentes reutilizáveis
│   │   └── pages/          # Páginas da aplicação
│   └── package.json
├── data/                   # Dados e modelos
├── docs/                   # Documentação
└── docker-compose.yml      # Orquestração de containers
```

## 🚀 Tecnologias Utilizadas

### Backend
- **Python 3.11** - Linguagem principal
- **FastAPI** - Framework web moderno
- **SQLAlchemy** - ORM para banco de dados
- **PostgreSQL** - Banco de dados relacional
- **NumPy/Pandas** - Processamento de dados
- **Scikit-learn** - Machine Learning
- **TensorFlow** - Deep Learning

### Frontend
- **React 18** - Framework frontend
- **TypeScript** - Tipagem estática
- **Material-UI** - Componentes visuais
- **Recharts** - Gráficos e visualizações
- **Axios** - Cliente HTTP

### DevOps
- **Docker** - Containerização
- **Docker Compose** - Orquestração local
- **PostgreSQL** - Banco de dados

## 🛠️ Instalação e Configuração

### Pré-requisitos
- Docker e Docker Compose
- Git
- Node.js 18+ (para desenvolvimento frontend)
- Python 3.11+ (para desenvolvimento backend)

### 1. Clone o Repositório
```bash
git clone https://github.com/seu-usuario/onora-obras.git
cd onora-obras
```

### 2. Configuração com Docker (Recomendado)
```bash
# Iniciar todos os serviços
docker-compose up -d

# Verificar status dos containers
docker-compose ps

# Acessar logs
docker-compose logs -f backend
```

### 3. Configuração Manual

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

pip install -r requirements.txt
uvicorn main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm start
```

#### Banco de Dados
```bash
# PostgreSQL local (sandbox)
createdb onora_demo
psql onora_demo < init.sql
```

### 📈 Operações de IA
- **Versionar dados**: `python -m app.scripts.build_datasets --tag <identificador>`
- **Treinar modelo de custos**: `python -m app.ai.training_pipeline`
- **Monitorar execução**: `GET http://localhost:8000/api/analytics/metrics`
- **Registrar feedback humano**: `POST http://localhost:8000/api/feedback`
- Documentação complementar em `docs/ARCHITECTURE.md` e controles em `docs/SECURITY.md`.

## 🌐 Acesso à Aplicação

- **Frontend**: http://localhost:3000
- **API Backend**: http://localhost:8000
- **Documentação API**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432 (usuário: demo_admin, senha: demo_password_123)

## 📱 Funcionalidades Detalhadas

### Dashboard Principal
- Visão geral de todos os projetos
- Métricas de equipamentos disponíveis
- Gráficos de custos por tipo de material
- Indicadores de eficiência

### Gestão de Projetos
- ✅ Criar novos projetos rodoviários
- ✅ Acompanhar status (planejamento/execução/finalizado)
- ✅ Definir tipo de estrada (urbana/rural/rodovia)
- ✅ Controlar orçamentos e extensões

### Estimativas Inteligentes
- ✅ Predição automática de custos com IA
- ✅ Consideração de fatores regionais
- ✅ Análise de economia de escala
- ✅ Base de dados histórica de materiais

### Analytics Avançados
- ✅ Análise de progresso por projeto
- ✅ Métricas de eficiência geral
- ✅ Identificação de projetos em atraso
- ✅ Relatórios de utilização de equipamentos

## 🤖 Módulos de IA

### 1. Preditor de Custos (`cost_predictor.py`)
- **Algoritmo**: Regressão com fatores regionais
- **Confiança**: 85-95% para materiais conhecidos
- **Fatores**: Localização, tipo de projeto, quantidade, mercado

### 2. Preditor de Cronogramas (`schedule_predictor.py`)
- **Algoritmo**: Análise de produtividade + fatores climáticos
- **Fatores**: Tipo de atividade, clima, equipamentos, localização
- **Saída**: Cronograma detalhado + identificação de riscos

### 3. Otimizador de Recursos (`resource_optimizer.py`)
- **Algoritmo**: Algoritmo genético para otimização
- **Objetivo**: Minimizar custos e tempo de execução
- **Resultado**: Alocação ótima de equipamentos

## 📊 Dados e Modelos

### Base de Materiais
- Asfalto, concreto, brita, areia, cimento
- Aço, tubulação, sinalização, meio-fio
- Custos históricos regionalizados
- Fatores de variação de mercado

### Equipamentos Suportados
- Escavadeiras, motoniveladoras
- Rolos compactadores, caminhões
- Retroescavadeiras
- Custos operacionais e produtividade

## 🔐 Segurança e Boas Práticas

- ✅ Validação de dados com Pydantic
- ✅ Tratamento de erros robusto
- ✅ Logs estruturados
- ✅ Separação de ambientes
- ✅ Containerização com Docker

## 🧪 Testes

```bash
# Backend
cd backend
pytest tests/

# Frontend
cd frontend
npm test
```

## 📈 Roadmap

### Fase 1 (Atual) ✅
- [x] Sistema base com CRUD de projetos
- [x] IA para estimativas de custos
- [x] Dashboard com métricas básicas
- [x] Gestão de equipamentos

### Fase 2 (Próxima)
- [ ] Sistema de autenticação e usuários
- [ ] Integração com APIs de preços de materiais
- [ ] Relatórios PDF automatizados
- [ ] Notificações em tempo real
- [ ] Mobile app (React Native)

### Fase 3 (Futuro)
- [ ] Integração com drones para monitoramento
- [ ] IA para análise de imagens de progresso
- [ ] Sistema de licitações automatizado
- [ ] Blockchain para contratos inteligentes

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 🆘 Suporte

- **Email**: contato@demo-onora.local
- **Documentação**: [Wiki do Projeto](https://github.com/seu-usuario/onora-obras/wiki)
- **Issues**: [GitHub Issues](https://github.com/seu-usuario/onora-obras/issues)

## 🙏 Agradecimentos

- Empresas de construção civil que forneceram dados históricos
- Comunidade open source por ferramentas e bibliotecas
- Engenheiros e especialistas em construção rodoviária

---

**Desenvolvido com ❤️ para revolucionar a construção civil rodoviária através da Inteligência Artificial**