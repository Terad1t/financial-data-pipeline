# Arquitetura da Pipeline Financeira

## 📐 Visão Geral

Este documento detalha a arquitetura da pipeline ETL de dados financeiros, desde a geração de dados sintéticos até a persistência no PostgreSQL, orquestrada pelo Apache Airflow.

```
┌──────────────────────┐
│   Data Generator     │  ← Faker (1000 users, 5 merchants, 500 devices, 10k transactions)
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   CSV Files (Raw)    │  ← /data/raw/*.csv (gerado em extract_data.py)
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   Transform (Pandas) │  ← Limpeza, validação e normalização
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  CSV Files (Proc.)   │  ← /data/processed/*.csv
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   PostgreSQL Load    │  ← SQLAlchemy insere em 4 tabelas com integridade
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   PostgreSQL (OLTP)  │  ← Banco com schema + índices + constraints
└──────────────────────┘
```

## 🏗️ Componentes Principais

### 1. **Generator** (`app/generator/`)
Gera dados sintéticos usando a biblioteca Faker.

**Arquivos:**
- `generate_users.py` — 1000 usuários com nome, email, país
- `generate_merchants.py` — 5 comerciantes com categoria e país
- `generate_devices.py` — 500 dispositivos com tipo de SO e IP
- `generate_transactions.py` — 10.000 transações com referências às tabelas anteriores
- `main.py` — Orquestrador de geração

**Saída:** CSV files em `/data/*.csv`

### 2. **ETL** (`app/etl/`)

#### **extract_data.py**
1. Dispara todos os generators
2. Copia os CSVs para `/data/raw/`
3. Usa logging configurável (INFO/DEBUG)

**Dependências:** Faker, subprocess

#### **transform_data.py**
Processa cada CSV com pandas:

| Tabela | Transformação |
|--------|----------------|
| users | Rename `full_name` → `name`; Fill nulls em country |
| merchants | Fill nulls em country |
| devices | Fill nulls em device_type, os, ip_address (padrão "0.0.0.0") |
| transactions | Parse dates, convert booleans, round amounts |

**Saída:** `/data/processed/*.csv`

#### **load_data.py**
1. Conecta ao PostgreSQL (via `.env`)
2. **DROP & CREATE** schema (resets a cada execução)
3. Insere dados em ordem: users → merchants → devices → transactions
4. Cria índices e constraints

**Importante:** Usa `to_sql()` do SQLAlchemy com `if_exists='append'`

#### **logging_config.py**
Centraliza configuração de logs em stdout e arquivo (`logs/etl.log`).

### 3. **Airflow DAG** (`app/etl/dags/financial_etl_dag.py`)

**Fluxo:**
```
extract (30 min timeout) → transform (30 min timeout) → load (30 min timeout)
```

**Features:**
- **Retry:** 2 tentativas com 5 minutos entre tentativas
- **Schedule:** Diariamente às 2 AM (`0 2 * * *`)
- **SLA:** 2 horas de execução total
- **Volumes compartilhados:** `/app/data` persistido entre tasks

**DockerOperators:**
Cada task roda um container separado com a imagem `financial-data-pipeline-etl:latest` na rede `financial-data-pipeline_default`.

### 4. **Schema PostgreSQL** (`sql/init.sql`)

#### Tabelas

**users**
```sql
id (PK) | name | email (UNIQUE) | country | created_at
```

**merchants**
```sql
id (PK) | name | category | country | created_at
```

**devices**
```sql
id (PK) | device_type | os | ip_address | created_at
```

**transactions**
```sql
id (PK) | user_id (FK) | merchant_id (FK) | device_id (FK) | amount | transaction_type | is_fraud | created_at
```

#### Índices
- `idx_users_email` — Busca rápida por email
- `idx_transactions_user_id` — Queries por usuário
- `idx_transactions_merchant_id` — Queries por comerciante
- `idx_transactions_device_id` — Queries por dispositivo

#### Constraints
- **Foreign Keys com CASCADE DELETE** — Deletar user deleta suas transações
- **NOT NULL** em colunas críticas
- **UNIQUE** em email de usuário

## 🐳 Docker Compose

**Serviços:**

| Serviço | Imagem | Porta | Volume | Healthcheck |
|---------|--------|-------|--------|-------------|
| postgres | postgres:16 | 5432 | postgres_data | pg_isready (10s) |
| pgadmin | dpage/pgadmin4 | 5050 | - | - |
| airflow | apache/airflow:2.7.1 | 8080 | airflow_home | curl /health (30s) |
| etl | custom (Dockerfile) | - | financial_pipeline_data | - |

**Volumes:**
- `postgres_data` — Persistência do banco
- `financial_pipeline_data` — CSVs compartilhados entre tasks Airflow
- `airflow_home` — Metadata e logs do Airflow

## 🔄 Fluxo de Dados

### Passo a Passo

1. **Generate** (Faker)
   - Cria 1000 users, 5 merchants, 500 devices
   - Cria 10.000 transações com FK válidas

2. **Extract** (subprocess + shutil)
   - Move CSVs para `data/raw/`
   - Log: "Copied users.csv → data/raw/users.csv"

3. **Transform** (pandas)
   - Lê de `data/raw/`
   - Limpa tipos, preenche nulls, valida ranges
   - Escreve em `data/processed/`
   - Log: "Saved processed file: transactions.csv (10000 rows)"

4. **Load** (SQLAlchemy)
   - DROP schema existente
   - CREATE novo schema com índices
   - Insere com `to_sql(conn, 'users', if_exists='append')`
   - Log: "Users loaded: 1000"

5. **Persistência** (PostgreSQL)
   - Dados ficam no `postgres_data` volume
   - Acessível via pgAdmin ou CLI

## ⚠️ Decisões de Design

### Por que DROP & CREATE em vez de UPSERT?
- Garantir dados limpos sem registros antigos
- Evitar duplicação em reexecução
- Simplifica restart da pipeline

### Por que Docker para ETL no Airflow?
- Isolamento de ambiente (dependencies não conflitam)
- Escalabilidade (múltiplos containers paralelos)
- Versionamento da imagem (`financial-data-pipeline-etl:latest`)

### Por que Share Volume `/app/data`?
- extract gera CSVs
- transform os lê e processa
- load os consome
- Sem volume, containers não conseguem compartilhar

### Por que 2h SLA?
- Cada task: 30 min máx
- Total: extract (30m) + transform (30m) + load (30m) = 90 min
- Buffer de 30 min para retry

## 🧪 Testes

### Testes Unitários (pytest)

```bash
pytest tests/test_schema.py      # Valida schema do banco
pytest tests/test_integrity.py   # Valida FK, PK, NOT NULL
pytest -v                        # Rodas todos com verbose
```

**Cobertura:**
- Schema: Tabelas, colunas, tipos, índices, constraints
- Integridade: FK violations, cascade delete, unique violations
- Transformações: Tipos de dados, null handling, ranges

### Testes de Integração
```bash
docker compose up -d postgres
docker compose run --rm etl pytest tests/
```

## 📊 Monitoramento

### Airflow UI
- URL: `http://localhost:8080`
- Visualizar DAG runs e status de tasks
- Logs de cada execução

### Logs da Pipeline
```bash
docker compose logs -f etl        # Logs do container ETL
docker compose logs -f airflow    # Logs do Airflow
```

### Checagem de Dados
```bash
docker compose exec postgres psql -U admin -d financial_db \
  -c "SELECT count(*) FROM transactions WHERE is_fraud = true"
```

## 🚀 Deploy

### Desenvolvimento
```bash
docker compose up -d  # Sobe tudo
docker compose down   # Para tudo (mantém dados)
```

### Produção (future)
- Usar RDS em vez de container Postgres
- Armazenar logs em S3
- Usar CloudWatch para alertas
- Escalar Airflow workers conforme volume

## 📝 Próximas Melhorias

- [ ] Alertas por Slack quando DAG falha
- [ ] Testes de carga (10M transações)
- [ ] Incrementalidade (apenas novos dados diários)
- [ ] Data quality checks pós-load
- [ ] Backup automático do PostgreSQL
