"""
Configuração de fixtures para testes da pipeline financeira.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Adicionar app ao path
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

load_dotenv()

# Usar banco de testes
TEST_DB_USER = os.getenv("DB_USER", "admin")
TEST_DB_PASSWORD = os.getenv("DB_PASSWORD", "admin")
TEST_DB_HOST = os.getenv("DB_HOST", "localhost")
TEST_DB_PORT = os.getenv("DB_PORT", "5432")
TEST_DB_NAME = "financial_db_test"

TEST_DATABASE_URL = f"postgresql+psycopg://{TEST_DB_USER}:{TEST_DB_PASSWORD}@{TEST_DB_HOST}:{TEST_DB_PORT}/{TEST_DB_NAME}"


@pytest.fixture(scope="session")
def test_engine():
    """Cria engine para banco de testes."""
    # Conectar ao postgres para criar banco de testes
    main_url = f"postgresql+psycopg://{TEST_DB_USER}:{TEST_DB_PASSWORD}@{TEST_DB_HOST}:{TEST_DB_PORT}/postgres"
    engine = create_engine(main_url, isolation_level="AUTOCOMMIT")
    
    with engine.connect() as conn:
        # Dropar banco se existir
        conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
        conn.execute(text(f"CREATE DATABASE {TEST_DB_NAME}"))
    
    engine.dispose()
    
    # Retornar engine do banco de testes
    return create_engine(TEST_DATABASE_URL)


@pytest.fixture(scope="session")
def setup_test_schema(test_engine):
    """Cria schema necessário no banco de testes."""
    with test_engine.connect() as conn:
        with conn.begin():
            # Criar tabelas
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    country VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS merchants (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    category VARCHAR(100),
                    country VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS devices (
                    id SERIAL PRIMARY KEY,
                    device_type VARCHAR(50) NOT NULL,
                    os VARCHAR(50),
                    ip_address VARCHAR(45),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    merchant_id INTEGER REFERENCES merchants(id) ON DELETE CASCADE,
                    device_id INTEGER REFERENCES devices(id) ON DELETE CASCADE,
                    amount DECIMAL(10, 2) NOT NULL,
                    transaction_type VARCHAR(50),
                    is_fraud BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Criar índices
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_merchant_id ON transactions(merchant_id)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_device_id ON transactions(device_id)"))
    
    return test_engine


@pytest.fixture(scope="function")
def clean_database(setup_test_schema):
    """Limpar dados entre testes (manter schema)."""
    engine = setup_test_schema
    
    with engine.connect() as conn:
        with conn.begin():
            conn.execute(text("DELETE FROM transactions"))
            conn.execute(text("DELETE FROM devices"))
            conn.execute(text("DELETE FROM merchants"))
            conn.execute(text("DELETE FROM users"))
    
    yield engine
    
    # Cleanup após teste
    with engine.connect() as conn:
        with conn.begin():
            conn.execute(text("DELETE FROM transactions"))
            conn.execute(text("DELETE FROM devices"))
            conn.execute(text("DELETE FROM merchants"))
            conn.execute(text("DELETE FROM users"))


@pytest.fixture
def db_session(clean_database):
    """Sessão de banco para testes."""
    Session = sessionmaker(bind=clean_database)
    session = Session()
    yield session
    session.close()
