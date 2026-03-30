"""
Logger configurado - Logging mejorado con rotación
"""
import logging
import logging.handlers
from pathlib import Path


def setup_logger(
    name: str,
    log_file: str = "drive_organizer.log",
    level: int = logging.INFO,
    max_bytes: int = 5242880,  # 5MB
    backup_count: int = 3
) -> logging.Logger:
    """Configura un logger con rotación de archivos"""

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Crear directorio de logs si no existe
    log_path = Path(log_file)
    log_path.parent.mkdir(exist_ok=True)

    # Formatter
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)-8s [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Handler con rotación
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
