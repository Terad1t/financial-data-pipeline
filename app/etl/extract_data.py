from pathlib import Path
import sys

# Ensure project root is on sys.path so 'app' package imports work when running
# the script directly inside the container (python app/etl/extract_data.py)
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

import shutil
import subprocess
from app.etl.logging_config import configure_logging, get_logger
import logging
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
SOURCE_FILES = [
    "users.csv",
    "merchants.csv",
    "devices.csv",
    "transactions.csv",
]
GENERATOR_SCRIPTS = [
    BASE_DIR / "app" / "generator" / "generate_users.py",
    BASE_DIR / "app" / "generator" / "generate_merchants.py",
    BASE_DIR / "app" / "generator" / "generate_devices.py",
    BASE_DIR / "app" / "generator" / "generate_transactions.py",
]

configure_logging()
logger = get_logger("etl.extract")


def ensure_directories() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def run_generators() -> None:
    for script in GENERATOR_SCRIPTS:
        logger.info("Running generator: %s", script.name)
        subprocess.run([sys.executable, str(script)], cwd=BASE_DIR, check=True)


def copy_raw_files() -> None:
    for filename in SOURCE_FILES:
        source = DATA_DIR / filename
        target = RAW_DIR / filename
        if not source.exists():
            logger.error("Missing generated file: %s", source)
            raise FileNotFoundError(f"Missing generated file: {source}")
        shutil.copy2(source, target)
        logger.info("Copied %s -> %s", source, target)


def extract_all() -> None:
    ensure_directories()
    try:
        run_generators()
        copy_raw_files()
    except subprocess.CalledProcessError as exc:
        logger.exception("Generator failed: %s", exc)
        sys.exit(1)
    except Exception:
        logger.exception("Extraction failed")
        sys.exit(1)

    logger.info("Extraction completed successfully.")


if __name__ == "__main__":
    extract_all()
