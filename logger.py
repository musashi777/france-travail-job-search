import logging
import sys

def get_logger(name: str) -> logging.Logger:
    """
    Configure et retourne un logger qui écrit sur stderr.
    """
    logger = logging.getLogger(name)
    # Évite d'ajouter plusieurs handlers si la fonction est appelée plusieurs fois
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        handler = logging.StreamHandler(sys.stderr)
        formatter = logging.Formatter(
            '[%(asctime)s] [%(name)s] [%(levelname)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger
