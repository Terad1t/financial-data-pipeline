from pathlib import Path
import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(log_file: str | Path = "logs/etl.log") -> None:
    """Configure root logger with StreamHandler and RotatingFileHandler.

    LOG_LEVEL can be set via environment variable (e.g. in .env): LOG_LEVEL=DEBUG
    """
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    root = logging.getLogger()
    root.setLevel(level)

    formatter = logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")

    # Stream handler (stdout)
    if not any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        sh = logging.StreamHandler()
        sh.setFormatter(formatter)
        root.addHandler(sh)

    # Ensure logs folder exists
    Path(log_file).resolve().parent.mkdir(parents=True, exist_ok=True)

    # Rotating file handler
    fh = RotatingFileHandler(str(log_file), maxBytes=5 * 1024 * 1024, backupCount=5)
    fh.setFormatter(formatter)
    root.addHandler(fh)


def get_logger(name: str = __name__) -> logging.Logger:
    return logging.getLogger(name)
