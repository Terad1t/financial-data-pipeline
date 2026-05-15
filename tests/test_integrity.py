"""
Testes de integridade e validação de dados da pipeline ETL.
"""
import pandas as pd
import pytest
from pathlib import Path
from sqlalchemy import text
import sys

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from app.etl.transform_data import transform_users, transform_merchants, transform_devices, transform_transactions


def test_transform_users_columns():
    """Validar que transform_users retorna colunas esperadas."""
    # Este teste assume que os CSVs brutos existem
    try:
        df = transform_users()
        expected_cols = {'name', 'email', 'country'}
        assert set(df.columns) == expected_cols
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transform_merchants_columns():
    """Validar que transform_merchants retorna colunas esperadas."""
    try:
        df = transform_merchants()
        expected_cols = {'name', 'category', 'country'}
        assert set(df.columns) == expected_cols
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transform_devices_columns():
    """Validar que transform_devices retorna colunas esperadas."""
    try:
        df = transform_devices()
        expected_cols = {'device_type', 'os', 'ip_address'}
        assert set(df.columns) == expected_cols
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transform_transactions_columns():
    """Validar que transform_transactions retorna colunas esperadas."""
    try:
        df = transform_transactions()
        expected_cols = {'user_id', 'merchant_id', 'device_id', 'amount', 'transaction_type', 'is_fraud', 'created_at'}
        assert set(df.columns) == expected_cols
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transactions_amount_is_numeric():
    """Validar que amounts em transações são numéricos."""
    try:
        df = transform_transactions()
        assert pd.api.types.is_numeric_dtype(df['amount'])
        assert (df['amount'] > 0).all() or (df['amount'] >= 0).all()
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transactions_is_fraud_is_boolean():
    """Validar que is_fraud é booleano."""
    try:
        df = transform_transactions()
        assert df['is_fraud'].dtype == bool
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_transactions_created_at_is_datetime():
    """Validar que created_at é datetime."""
    try:
        df = transform_transactions()
        assert pd.api.types.is_datetime64_any_dtype(df['created_at'])
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_users_have_no_null_emails():
    """Validar que não há null em emails."""
    try:
        df = transform_users()
        assert df['email'].notna().all()
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_merchants_have_no_null_names():
    """Validar que não há null em nomes de merchants."""
    try:
        df = transform_merchants()
        assert df['name'].notna().all()
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_devices_have_no_null_device_type():
    """Validar que não há null em device_type."""
    try:
        df = transform_devices()
        assert df['device_type'].notna().all()
    except FileNotFoundError:
        pytest.skip("CSVs de teste não disponíveis")


def test_cascade_delete_transactions(clean_database):
    """Validar que deletar usuário deleta suas transações (CASCADE)."""
    with clean_database.connect() as conn:
        with conn.begin():
            # Inserir dados
            conn.execute(text("""
                INSERT INTO users (name, email, country) VALUES ('Test User', 'test@example.com', 'US')
            """))
            conn.execute(text("""
                INSERT INTO merchants (name, category, country) VALUES ('Test Merchant', 'Retail', 'US')
            """))
            conn.execute(text("""
                INSERT INTO devices (device_type, os, ip_address) VALUES ('Mobile', 'iOS', '192.168.1.1')
            """))
            conn.execute(text("""
                INSERT INTO transactions (user_id, merchant_id, device_id, amount, transaction_type, is_fraud)
                VALUES (1, 1, 1, 100.00, 'payment', FALSE)
            """))
        
        # Verificar transação foi inserida
        result = conn.execute(text("SELECT COUNT(*) FROM transactions")).scalar()
        assert result == 1
        
        # Deletar usuário
        with conn.begin():
            conn.execute(text("DELETE FROM users WHERE id = 1"))
        
        # Verificar que transação foi deletada (CASCADE)
        result = conn.execute(text("SELECT COUNT(*) FROM transactions")).scalar()
        assert result == 0


def test_foreign_key_constraint_violation(clean_database):
    """Validar que não é possível inserir transação com user_id inválido."""
    with clean_database.connect() as conn:
        with conn.begin():
            conn.execute(text("""
                INSERT INTO merchants (name, category, country) VALUES ('Test Merchant', 'Retail', 'US')
            """))
            conn.execute(text("""
                INSERT INTO devices (device_type, os, ip_address) VALUES ('Mobile', 'iOS', '192.168.1.1')
            """))
        
        # Tentar inserir com user_id inválido deve falhar
        with pytest.raises(Exception):
            with conn.begin():
                conn.execute(text("""
                    INSERT INTO transactions (user_id, merchant_id, device_id, amount, transaction_type, is_fraud)
                    VALUES (999, 1, 1, 100.00, 'payment', FALSE)
                """))
