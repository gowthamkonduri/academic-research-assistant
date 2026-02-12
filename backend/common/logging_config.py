import logging
import sys
from common.settings import get_settings

def setup_logging() -> logging.Logger:

    settings = get_settings()

    log_level_str = settings.log_level.upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    #Configure root logger
    logger = logging.getLogger("rag_assistant")
    logger.setLevel(log_level)

    #prevent duplicate
    if logger.hasHandlers():
        logger.handlers.clear()

    # console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    #progfessional formatter with timestamps
    formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(console_handler)
    
    # silence noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    return logger

# Initialize logging immediately on import
logger = setup_logging()