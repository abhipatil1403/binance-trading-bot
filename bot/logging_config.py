import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(log_file="logs/trading_bot.log", log_level=logging.INFO):
    """
    Sets up logging to both console and a rotating file.
    Creates the logs directory if it does not exist.
    """
    # Ensure logs directory exists
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Base configuration for logging
    logger = logging.getLogger("trading_bot")
    logger.setLevel(log_level)
    
    # Avoid duplicate handlers if setup is called multiple times
    if logger.handlers:
        return logger

    # Formatter for logs
    file_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s [%(filename)s:%(lineno)d]: %(message)s'
    )
    console_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )

    # File handler (rotates at 5MB, keeps 3 backups)
    file_handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8')
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(log_level)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.WARNING) # Only display warnings/errors to stderr directly via logging, or INFO if needed.
    logger.addHandler(console_handler)

    return logger

# Get default logger instance
logger = logging.getLogger("trading_bot")
