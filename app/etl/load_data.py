import os
from pathlib import Path
import sys

# Ensure project root is on sys.path so 'app' package imports work when running
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

from app.etl.logging_config import configure_logging, get_logger
import logging

load_dotenv()
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"

DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "admin")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "financial_db")

DATABASE_URL = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

configure_logging()
logger = get_logger("etl.load")


def read_csv(filename: str, **kwargs) -> pd.DataFrame:
    processed_path = PROCESSED_DIR / filename
    source_path = processed_path if processed_path.exists() else DATA_DIR / filename
    logger.info("Reading file for load: %s", source_path)
    return pd.read_csv(source_path, encoding="utf-8-sig", **kwargs)


def load_all() -> None:
    users_df = read_csv("users.csv").rename(columns={"full_name": "name"})
    merchants_df = read_csv("merchants.csv")
    devices_df = read_csv("devices.csv")
    transactions_df = read_csv(
        "transactions.csv",
        parse_dates=["created_at"],
    )
    transactions_df["is_fraud"] = transactions_df["is_fraud"].astype(str).str.lower().eq("true")

    schema_statements = [
        "DROP TABLE IF EXISTS transactions CASCADE",
        "DROP TABLE IF EXISTS devices CASCADE",
        "DROP TABLE IF EXISTS merchants CASCADE",
        "DROP TABLE IF EXISTS users CASCADE",
        """
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            country VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE merchants (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            category VARCHAR(100),
            country VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE devices (
            id SERIAL PRIMARY KEY,
            device_type VARCHAR(50) NOT NULL,
            os VARCHAR(50),
            ip_address VARCHAR(45),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE transactions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            merchant_id INTEGER REFERENCES merchants(id) ON DELETE CASCADE,
            device_id INTEGER REFERENCES devices(id) ON DELETE CASCADE,
            amount DECIMAL(10, 2) NOT NULL,
            transaction_type VARCHAR(50),
            is_fraud BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        "CREATE INDEX idx_users_email ON users(email)",
        "CREATE INDEX idx_devices_device_type ON devices(device_type)",
        "CREATE INDEX idx_transactions_user_id ON transactions(user_id)",
        "CREATE INDEX idx_transactions_merchant_id ON transactions(merchant_id)",
        "CREATE INDEX idx_transactions_device_id ON transactions(device_id)",
        "CREATE INDEX idx_transactions_date ON transactions(created_at)",
    ]

    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("SELECT 1")
            logger.info("Database connected!")

            for statement in schema_statements:
                conn.exec_driver_sql(statement)

            users_df.to_sql("users", conn, if_exists="append", index=False)
            logger.info("Users loaded: %d", len(users_df))
            merchants_df.to_sql("merchants", conn, if_exists="append", index=False)
            logger.info("Merchants loaded: %d", len(merchants_df))
            devices_df.to_sql("devices", conn, if_exists="append", index=False)
            logger.info("Devices loaded: %d", len(devices_df))
            transactions_df.to_sql("transactions", conn, if_exists="append", index=False)
            logger.info("Transactions loaded: %d", len(transactions_df))

    except Exception:
        logger.exception("Load failed")
        raise


if __name__ == "__main__":
    load_all()