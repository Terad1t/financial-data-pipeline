from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"


def ensure_directories() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def read_raw_csv(filename: str, **kwargs) -> pd.DataFrame:
    path = RAW_DIR / filename
    if not path.exists():
        path = DATA_DIR / filename
    return pd.read_csv(path, encoding="utf-8-sig", **kwargs)


def transform_users() -> pd.DataFrame:
    users_df = read_raw_csv("users.csv")
    users_df = users_df.rename(columns={"full_name": "name"})
    users_df["country"] = users_df["country"].fillna("Unknown")
    return users_df[["name", "email", "country"]]


def transform_merchants() -> pd.DataFrame:
    merchants_df = read_raw_csv("merchants.csv")
    merchants_df["country"] = merchants_df["country"].fillna("Unknown")
    return merchants_df[["name", "category", "country"]]


def transform_devices() -> pd.DataFrame:
    devices_df = read_raw_csv("devices.csv")
    devices_df["device_type"] = devices_df["device_type"].fillna("Unknown")
    devices_df["os"] = devices_df["os"].fillna("Unknown")
    devices_df["ip_address"] = devices_df["ip_address"].fillna("0.0.0.0")
    return devices_df[["device_type", "os", "ip_address"]]


def transform_transactions() -> pd.DataFrame:
    transactions_df = read_raw_csv("transactions.csv")
    transactions_df["amount"] = pd.to_numeric(transactions_df["amount"], errors="coerce").round(2)
    transactions_df["is_fraud"] = (
        transactions_df["is_fraud"].astype(str).str.lower().isin(["true", "1", "yes"])
    )
    transactions_df["created_at"] = pd.to_datetime(transactions_df["created_at"], errors="coerce")
    return transactions_df[
        ["user_id", "merchant_id", "device_id", "amount", "transaction_type", "is_fraud", "created_at"]
    ]


def transform_all() -> dict[str, pd.DataFrame]:
    ensure_directories()

    transformed_frames = {
        "users.csv": transform_users(),
        "merchants.csv": transform_merchants(),
        "devices.csv": transform_devices(),
        "transactions.csv": transform_transactions(),
    }

    for filename, dataframe in transformed_frames.items():
        dataframe.to_csv(PROCESSED_DIR / filename, index=False, encoding="utf-8")

    print("Transformation completed successfully.")
    return transformed_frames


if __name__ == "__main__":
    transform_all()
