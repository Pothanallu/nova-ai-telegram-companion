import logging
import os

os.makedirs("logs", exist_ok=True)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

# ==========================
# Main Nova Logger
# ==========================

logger = logging.getLogger("Nova")
logger.setLevel(logging.INFO)

nova_handler = logging.FileHandler(
    "logs/nova.log",
    encoding="utf-8"
)

nova_handler.setFormatter(
    formatter
)

console_handler = logging.StreamHandler()
console_handler.setFormatter(
    formatter
)

logger.addHandler(nova_handler)
logger.addHandler(console_handler)

# ==========================
# Report Logger
# ==========================

report_logger = logging.getLogger(
    "NovaReports"
)

report_logger.setLevel(
    logging.INFO
)

report_handler = logging.FileHandler(
    "logs/reports.log",
    encoding="utf-8"
)

report_handler.setFormatter(
    formatter
)

report_logger.addHandler(
    report_handler
)

# ==========================
# Error Logger
# ==========================

error_logger = logging.getLogger(
    "NovaErrors"
)

error_logger.setLevel(
    logging.ERROR
)

error_handler = logging.FileHandler(
    "logs/errors.log",
    encoding="utf-8"
)

error_handler.setFormatter(
    formatter
)

error_logger.addHandler(
    error_handler
)