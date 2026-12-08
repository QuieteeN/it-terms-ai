
# backend/utils/logging.py

import logging
import logging.config
import os
import sys
from datetime import datetime
from pathlib import Path

from backend.core.config import get_settings


# Directory and filenames
LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

today = datetime.now().strftime("%Y%m%d")
LOG_FILE = LOG_DIR / f"it_terms_{today}.log"
ERROR_FILE = LOG_DIR / f"errors_{today}.log"

settings = get_settings()
DEFAULT_LEVEL = logging.DEBUG if settings.DEBUG else logging.INFO
_JSON_MODE = os.getenv("LOG_JSON", "false").lower() == "true"


class CustomFormatter(logging.Formatter):
    """Colored formatter for terminal output."""

    COLORS = {
        logging.DEBUG: "\x1b[38;20m",
        logging.INFO: "\x1b[38;20m",
        logging.WARNING: "\x1b[33;20m",
        logging.ERROR: "\x1b[31;20m",
        logging.CRITICAL: "\x1b[31;1m",
    }

    RESET = "\x1b[0m"

    def format(self, record):
        text = super().format(record)

        if not sys.stdout.isatty():
            return text

        color = self.COLORS.get(record.levelno, "")
        return f"{color}{text}{self.RESET}"


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "console": {
            "()": CustomFormatter,
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
        "plain": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
        "json": {
            "()": "pythonjsonlogger.json.JsonFormatter",
            "format": (
                "asctime: %(asctime)s "
                "name: %(name)s "
                "levelname: %(levelname)s "
                "message: %(message)s "
                "module: %(module)s "
                "funcName: %(funcName)s "
                "lineno: %(lineno)d "
                "process: %(process)d "
                "thread: %(thread)d"
            ),
            "datefmt": "%Y-%m-%dT%H:%M:%S%z",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "console",
            "stream": sys.stdout,
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "json" if _JSON_MODE else "plain",
            "filename": str(LOG_FILE),
            "maxBytes": 10_485_760,
            "backupCount": 10,
            "encoding": "utf-8",
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "ERROR",
            "formatter": "json" if _JSON_MODE else "plain",
            "filename": str(ERROR_FILE),
            "maxBytes": 10_485_760,
            "backupCount": 5,
            "encoding": "utf-8",
        },
    },

    "loggers": {
        "sqlalchemy.engine": {
            "level": "WARNING",
            "propagate": False,
        },
        "httpcore": {
            "level": "WARNING",
            "propagate": False,
        },
        "httpx": {
            "level": "WARNING",
            "propagate": False,
        },
        "transformers": {
            "level": "WARNING",
            "propagate": False,
        },
        "sentence_transformers": {
            "level": "WARNING",
            "propagate": False,
        },
        "huggingface_hub": {
            "level": "WARNING",
            "propagate": False,
        },
        "urllib3": {
            "level": "WARNING",
            "propagate": False,
        },
    },

    "root": {
        "level": "DEBUG",
        "handlers": ["console", "file", "error_file"],
    },
}


def setup_logging(level=None):
    """Configure application logging."""
    if level is None:
        level = DEFAULT_LEVEL

    logging.config.dictConfig(LOGGING_CONFIG)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    return root_logger


logger = setup_logging()

__all__ = ["setup_logging", "logger"]
