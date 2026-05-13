# Financial Data Pipeline

Pipeline ETL para processamento e análise de dados financeiros com arquitetura baseada em Docker.

## 📋 Visão Geral

Este projeto implementa uma pipeline de dados que:
- Gera dados sintéticos de usuários, comerciantes, dispositivos e transações
- Carrega dados em PostgreSQL via ETL
- Fornece interface de gerenciamento via pgAdmin
- Suporta transformações e análises

## 🏗️ Estrutura do Projeto

```
financial-data-pipeline/
├── app/
│   ├── analytics/          # Queries e relatórios (WIP)
│   ├── database/           # Configurações de banco de dados
│   ├── etl/
│   │   ├── load_data.py    # Carregamento de dados em SQL
│   │   ├── load/           # Lógica de carregamento (WIP)
│   │   └── transform/      # Transformações de dados (WIP)
│   └── generator/
│       ├── main.py         # Orquestrador de geração
│       ├── generate_users.py
│       ├── generate_merchants.py
│       ├── generate_devices.py
│       └── generate_transactions.py
├── data/
│   ├── raw/                # CSVs originais
│   └── processed/          # Dados processados
├── sql/
│   ├── init.sql            # Schema e inicialização
│   ├── queries/            # Queries reutilizáveis
│   └── views/              # Views do banco
├── docker-compose.yml      # Orquestração de containers
├── Dockerfile              # Imagem do serviço ETL
├── pyproject.toml          # Dependências do projeto (uv)
└── .env                    # Variáveis de ambiente
```

## 🚀 Quick Start

### Com Docker (Recomendado)

1. **Inicie os serviços:**
   ```bash
   docker compose up -d postgres pgadmin
   ```

2. **Aguarde o Postgres estar pronto (healthcheck):**
   ```bash
   docker compose logs postgres
   ```

3. **Extraia os CSVs brutos:**
   ```bash
   docker compose run --rm etl python app/etl/extract_data.py
   ```

4. **Transforme os dados:**
   ```bash
   docker compose run --rm etl python app/etl/transform_data.py
   ```

5. **Rode o ETL para carregar os dados transformados:**
   ```bash
   docker compose run --rm etl python app/etl/load_data.py
   ```

6. **Acesse pgAdmin:**
   - URL: `http://localhost:5050`
   - Email: `admin@admin.com`
   - Senha: `admin`
   - Selecione o servidor `postgres` já configurado

### Local (sem Docker)

1. **Configure o ambiente Python:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # ou: source .venv/bin/activate  # macOS/Linux
   ```

2. **Instale dependências com uv:**
   ```bash
   uv sync
   ```

3. **Configure o Postgres:**
   - PostgreSQL deve estar rodando localmente em `localhost:5432`
   - Crie banco `financial_db` ou use o `.env` com suas credenciais

4. **Carregue os dados:**
   ```bash
   python app/etl/load_data.py
   ```

## 📦 Dependências

- **Python 3.11+** (recomendado via uv)
- **PostgreSQL 16** (Docker ou local)
- **Docker & Docker Compose** (para orquestração)

Pacotes Python:
- `sqlalchemy>=2.0.49` - ORM/SQL
- `pandas>=3.0.2` - Processamento de dados
- `psycopg[binary]>=3.3.4` - Driver PostgreSQL
- `python-dotenv>=1.2.2` - Variáveis de ambiente
- `faker>=40.15.0` - Geração de dados fictícios
- `beautifulsoup4>=4.14.3` - Web scraping
- `requests>=2.34.0` - HTTP client

## 🔧 Configuração

### Variáveis de Ambiente (`.env`)

```
DB_USER=admin
DB_PASSWORD=admin
DB_HOST=postgres           # Use 'localhost' se rodar localmente
DB_PORT=5432
DB_NAME=financial_db
```

### Schema do Banco

O script `sql/init.sql` cria automaticamente:

**Tabelas:**
- `users` - Usuários do sistema
- `merchants` - Comerciantes
- `devices` - Dispositivos dos usuários
- `transactions` - Transações financeiras

**Índices:**
- `idx_users_email` - Busca por email
- `idx_devices_user_id` - Dispositivos por usuário
- `idx_transactions_user_id` - Transações por usuário
- `idx_transactions_merchant_id` - Transações por comerciante
- `idx_transactions_date` - Transações por data

## 📊 Healthcheck

O serviço Postgres inclui healthcheck automático:
- **Interval:** 10s
- **Timeout:** 5s
- **Retries:** 5

O serviço ETL aguarda o Postgres estar **healthy** antes de iniciar.

## 🧪 Testes

```bash
# Testar conexão ao banco
python test_connection.py

# Dentro do container
docker compose run --rm etl python test_connection.py
```

## 📝 Comandos Úteis

```bash
# Subir todos os serviços
docker compose up -d

# Ver logs do Postgres
docker compose logs -f postgres

# Ver logs do ETL
docker compose logs -f etl

# Executar comando dentro do container ETL
docker compose exec etl python app/generator/main.py

# Parar e remover tudo
docker compose down

# Limpar volumes (dados do Postgres)
docker compose down -v
```

## 🔗 Acesso

| Serviço | URL | Credenciais |
|---------|-----|------------|
| pgAdmin | `http://localhost:5050` | admin@admin.com / admin |
| Postgres | `localhost:5432` | admin / admin |

## 📌 Status do Projeto

| Componente | Status | Notas |
|------------|--------|-------|
| Schema/DDL | ✅ | Tabelas, índices, constraints prontos |
| Extração | ✅ | `app/etl/extract_data.py` gera e copia os CSVs brutos |
| Transformações | ✅ | `app/etl/transform_data.py` gera os arquivos processados |
| Carregamento | ✅ | `users`, `merchants`, `devices` e `transactions` carregando com sucesso |
| Analytics | ⏳ | `app/analytics/` - WIP |
| Gerador de dados | ✅ | Faker gerando dados sintéticos |

## 🤝 Próximas Etapas

- [ ] Adicionar queries analíticas e views
- [ ] Configurar retry/backoff para ETL
- [ ] Adicionar testes unitários
- [ ] Documentação de arquitetura

