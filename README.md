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
│   ├── etl/
│   │   ├── dags/
│   │   │   └── financial_etl_dag.py    # Orquestração Airflow
│   │   ├── extract_data.py             # Geração e extração de CSVs
│   │   ├── transform_data.py           # Transformações pandas
│   │   ├── load_data.py                # Carga no PostgreSQL
│   │   └── logging_config.py           # Configuração de logs
│   └── generator/
│       ├── main.py                     # Orquestrador de geração
│       ├── generate_users.py
│       ├── generate_merchants.py
│       ├── generate_devices.py
│       └── generate_transactions.py
├── data/
│   ├── raw/                            # CSVs originais
│   └── processed/                      # Dados transformados
├── sql/
│   ├── init.sql                        # Schema e inicialização
│   ├── queries/                        # Queries analíticas
│   └── views/                          # Views do banco
├── logs/                               # Logs de execução
├── docker-compose.yml                  # Orquestração de containers
├── Dockerfile                          # Imagem do serviço ETL
├── pyproject.toml                      # Dependências do projeto (uv)
└── .env                                # Variáveis de ambiente
```

## 🚀 Quick Start

### Com Airflow & Docker (Recomendado)

1. **Subir todos os serviços (Postgres, Airflow, pgAdmin):**
   ```bash
   docker compose build etl
   docker compose up -d
   ```

2. **Acessar o Airflow:**
   - URL: `http://localhost:8080`
   - Usuário/Senha: `admin` / `admin`
   - Clique em **financial_etl** e dispare manualmente (Trigger DAG)

3. **Monitorar execução:**
   ```bash
   docker compose logs -f
   ```

4. **Verificar dados no PostgreSQL:**
   ```bash
   docker compose exec postgres psql -U admin -d financial_db \
     -c "SELECT 'users' as table, count(*) FROM users \
          UNION ALL SELECT 'merchants', count(*) FROM merchants \
          UNION ALL SELECT 'devices', count(*) FROM devices \
          UNION ALL SELECT 'transactions', count(*) FROM transactions"
   ```

5. **Acessar pgAdmin:**
   - URL: `http://localhost:5050`
   - Usuário/Senha: `admin@admin.com` / `admin`

### Alternativa: Rodar ETL isoladamente (sem Airflow)

```bash
# Extrair → Transformar → Carregar
docker compose run --rm etl python app/etl/extract_data.py
docker compose run --rm etl python app/etl/transform_data.py
docker compose run --rm etl python app/etl/load_data.py
```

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

- **Python 3.14** (recomendado via uv)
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

**Rodar testes com pytest:**
```bash
# Todos os testes (requer PostgreSQL rodando)
pytest tests/ -v

# Testes específicos
pytest tests/test_schema.py      # Schema do banco
pytest tests/test_integrity.py   # Integridade de dados

# Com cobertura
pytest tests/ --cov=app
```

**Cobertura:**
- ✅ Schema: Tabelas, colunas, tipos, índices
- ✅ Constraints: Foreign keys, unique, not null
- ✅ Transformações: Tipos de dados, null handling
- ✅ Cascade delete e integridade referencial

## 📐 Arquitetura

Ver [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) para:
- Fluxo de dados completo (gerador → CSV → PostgreSQL)
- Decisões de design (por que Docker, por que DROP & CREATE, etc)
- Monitoramento e debugging
- Próximas melhorias

**TL;DR:**
1. Faker gera 1000 users, 5 merchants, 500 devices, 10k transações
2. Extract: Move para `data/raw/`
3. Transform: Limpa com pandas, escreve em `data/processed/`
4. Load: INSERT no PostgreSQL com integridade
5. Airflow orquestra com retry (2x) e SLA (2h)

## 🧪 Testes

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
| Extração | ✅ | `app/etl/extract_data.py` gera e copia CSVs |
| Transformações | ✅ | `app/etl/transform_data.py` processa dados |
| Carregamento | ✅ | `load_data.py` insere no PostgreSQL |
| Orquestração Airflow | ✅ | DAG `financial_etl` com Docker operators |
| Gerador de dados | ✅ | Faker com 1000 users, 5 merchants, 500 devices, 10k transactions |
| Queries & Views | ✅ | Análises em `sql/queries/` e `sql/views/` |

## 🤝 Próximas Etapas

- [ ] Persistência de metadata do Airflow em volume
- [ ] Healthcheck para o serviço Airflow
- [ ] Testes unitários com pytest
- [ ] Alertas e SLAs no Airflow
- [ ] Documentação de arquitetura

## 📈 Analytics — Queries e Views

Adicionei a primeira leva de consultas analíticas e views SQL para uso direto no banco. Elas estão armazenadas em:

- [sql/queries/daily_revenue_summary.sql](sql/queries/daily_revenue_summary.sql#L1)
- [sql/queries/top_merchants_by_revenue.sql](sql/queries/top_merchants_by_revenue.sql#L1)
- [sql/queries/fraud_analysis_by_transaction_type.sql](sql/queries/fraud_analysis_by_transaction_type.sql#L1)
- [sql/views/v_transaction_enriched.sql](sql/views/v_transaction_enriched.sql#L1)
- [sql/views/v_daily_kpis.sql](sql/views/v_daily_kpis.sql#L1)

Como usar:

- Para aplicar as views diretamente ao banco (usando cliente `psql` local):

```bash
# a partir da raiz do projeto
psql -h localhost -U admin -d financial_db -f sql/views/v_transaction_enriched.sql
psql -h localhost -U admin -d financial_db -f sql/views/v_daily_kpis.sql
```

- Para executar uma query e ver o resultado com `psql`:

```bash
psql -h localhost -U admin -d financial_db -c "\i sql/queries/daily_revenue_summary.sql"
```

- Pelo pgAdmin: conecte ao servidor `postgres` (host `localhost:5432`), abra o Query Tool e carregue qualquer arquivo `.sql` (menu File → Open) ou cole o conteúdo.

Notas operacionais:

- As consultas assumem o schema atual gerado por `sql/init.sql` e as tabelas `users`, `merchants`, `devices`, `transactions`.
- O `psql` do host funciona quando o Postgres do Docker está mapeado para a porta `5432` (conforme `docker-compose.yml`).
- Se preferir que eu aplique as views automaticamente na inicialização do container Postgres, posso adicionar um mount ou copiar os arquivos para `/docker-entrypoint-initdb.d/`.

## **Logging & Execução do ETL**

- **Onde os logs ficam:** Os logs do ETL são escritos em stdout (visíveis com `docker compose logs -f etl`) e em arquivo rotativo em `logs/etl.log` dentro do container.
- **Nível de logs:** Defina `LOG_LEVEL` no arquivo [.env](.env) (ex: `LOG_LEVEL=DEBUG` ou `LOG_LEVEL=INFO`). O valor padrão é `INFO`.

- **Como rodar o ETL (recomendado via Docker):**

```bash
# build da imagem ETL (quando mudar código Python)
docker compose build --no-cache etl

# executar etapas isoladas
docker compose run --rm etl python app/etl/extract_data.py
docker compose run --rm etl python app/etl/transform_data.py
docker compose run --rm etl python app/etl/load_data.py

# ver logs em tempo real
docker compose logs -f etl
```

- **Persistir logs localmente (opcional):** monte um volume para `logs/` no `docker-compose.yml`, por exemplo:

```yaml
   etl:
      volumes:
         - ./logs:/app/logs
```

- **Rodando localmente sem Docker:** ative o `.venv` e execute os scripts diretamente:

```bash
.venv\Scripts\activate  # Windows
python app/etl/extract_data.py
python app/etl/transform_data.py
python app/etl/load_data.py
```

- **Observações:**
   - Os scripts agora usam um `RotatingFileHandler` (arquivo `logs/etl.log`) e também imprimem em stdout — ideal para `docker logs`.
   - Se preferir imports relativos (sem manipular `PYTHONPATH`), posso refatorar os `app/` imports para formas relativas.


