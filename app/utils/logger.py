import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)


def _setup_logger(
    name: str,
    log_filename: str,
    level: int = logging.INFO,
    to_console: bool = False
) -> logging.Logger:
    log = logging.getLogger(name)
    log.setLevel(level)
    log.propagate = False

    if not log.handlers:
        file_handler = RotatingFileHandler(
            LOG_DIR / log_filename,
            maxBytes=5 * 1024 * 1024,  # 5 MB per file
            backupCount=3,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        log.addHandler(file_handler)

        if to_console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            log.addHandler(console_handler)

    return log


# ==========================
# Main Nova Logger
# ==========================

logger = _setup_logger(
    name="Nova",
    log_filename="nova.log",
    level=logging.INFO,
    to_console=True
)


# ==========================
# Report Logger
# ==========================

report_logger = _setup_logger(
    name="NovaReports",
    log_filename="reports.log",
    level=logging.INFO,
    to_console=True
)


# ==========================
# Error Logger
# ==========================

error_logger = _setup_logger(
    name="NovaErrors",
    log_filename="errors.log",
    level=logging.ERROR,
    to_console=True
)