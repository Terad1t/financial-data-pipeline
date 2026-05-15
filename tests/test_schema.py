"""
Testes do schema do banco de dados.
"""
import pytest
from sqlalchemy import inspect, text


def test_users_table_exists(clean_database):
    """Verificar se tabela 'users' existe."""
    inspector = inspect(clean_database)
    assert 'users' in inspector.get_table_names()


def test_merchants_table_exists(clean_database):
    """Verificar se tabela 'merchants' existe."""
    inspector = inspect(clean_database)
    assert 'merchants' in inspector.get_table_names()


def test_devices_table_exists(clean_database):
    """Verificar se tabela 'devices' existe."""
    inspector = inspect(clean_database)
    assert 'devices' in inspector.get_table_names()


def test_transactions_table_exists(clean_database):
    """Verificar se tabela 'transactions' existe."""
    inspector = inspect(clean_database)
    assert 'transactions' in inspector.get_table_names()


def test_users_columns(clean_database):
    """Validar colunas da tabela 'users'."""
    inspector = inspect(clean_database)
    columns = {col['name']: col for col in inspector.get_columns('users')}
    
    assert 'id' in columns
    assert 'name' in columns
    assert 'email' in columns
    assert 'country' in columns
    assert 'created_at' in columns
    
    # Email deve ser único
    constraints = inspector.get_unique_constraints('users')
    emails_unique = any('email' in const for const in constraints)
    assert emails_unique


def test_transactions_foreign_keys(clean_database):
    """Validar foreign keys da tabela 'transactions'."""
    inspector = inspect(clean_database)
    fks = inspector.get_foreign_keys('transactions')
    
    fk_columns = {fk['constrained_columns'][0] for fk in fks}
    
    assert 'user_id' in fk_columns
    assert 'merchant_id' in fk_columns
    assert 'device_id' in fk_columns


def test_required_indexes_exist(clean_database):
    """Validar se índices críticos existem."""
    inspector = inspect(clean_database)
    
    # Índices esperados
    expected_indexes = {
        'users': ['idx_users_email'],
        'transactions': ['idx_transactions_user_id', 'idx_transactions_merchant_id', 'idx_transactions_device_id']
    }
    
    for table, expected_idx_list in expected_indexes.items():
        indexes = inspector.get_indexes(table)
        index_names = {idx['name'] for idx in indexes}
        
        for expected_idx in expected_idx_list:
            assert expected_idx in index_names, f"Índice {expected_idx} não encontrado em {table}"


def test_transactions_not_null_constraints(clean_database):
    """Validar constraints NOT NULL em transactions."""
    inspector = inspect(clean_database)
    columns = {col['name']: col for col in inspector.get_columns('transactions')}
    
    required_fields = ['user_id', 'merchant_id', 'device_id', 'amount', 'is_fraud']
    
    for field in required_fields:
        assert field in columns
        assert columns[field]['nullable'] is False, f"{field} deveria ser NOT NULL"


def test_insert_user_and_retrieve(clean_database):
    """Teste de inserção e recuperação de usuário."""
    with clean_database.connect() as conn:
        with conn.begin():
            conn.execute(text("""
                INSERT INTO users (name, email, country) 
                VALUES ('John Doe', 'john@example.com', 'US')
            """))
        
        result = conn.execute(text("""
            SELECT * FROM users WHERE email = 'john@example.com'
        """)).fetchone()
    
    assert result is not None
    assert result[1] == 'John Doe'
    assert result[3] == 'US'


def test_duplicate_email_rejected(clean_database):
    """Teste de rejeição de email duplicado."""
    with clean_database.connect() as conn:
        with conn.begin():
            conn.execute(text("""
                INSERT INTO users (name, email, country) 
                VALUES ('User 1', 'duplicate@example.com', 'US')
            """))
        
        # Tentar inserir email duplicado deve falhar
        with pytest.raises(Exception):  # IntegrityError do SQLAlchemy
            with conn.begin():
                conn.execute(text("""
                    INSERT INTO users (name, email, country) 
                    VALUES ('User 2', 'duplicate@example.com', 'UK')
                """))
