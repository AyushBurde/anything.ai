"""
Logging configuration for the trading bot.

Sets up dual logging:
  - Console: concise, human-readable output (INFO level)
  - File: detailed debug logs with timestamps (DEBUG level)
"""

import logging
import os
from datetime import datetime


def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """
    Configure and return the application logger.

    Args:
        log_dir: Directory to store log files. Created if it doesn't exist.

    Returns:
        Configured root logger for the trading bot.
    """
    os.makedirs(log_dir, exist_ok=True)

    # Log filename includes date for easy identification
    log_filename = datetime.now().strftime("trading_bot_%Y%m%d_%H%M%S.log")
    log_path = os.path.join(log_dir, log_filename)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Prevent duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    # --- File handler: captures everything (DEBUG+) ---
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)

    # --- Console handler: user-facing output (INFO+) ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_fmt = logging.Formatter("%(levelname)-8s | %(message)s")
    console_handler.setFormatter(console_fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("Logging initialized → %s", log_path)
    return logger
