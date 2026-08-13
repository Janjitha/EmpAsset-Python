import logging
import config
#configures application logger
def _build_logger() -> logging.Logger:
    logger = logging.getLogger("ams")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        file_handler = logging.FileHandler(config.LOG_FILE)
        formatter = logging.Formatter(
            # level-info, error, warning
            fmt="%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
# single shared logger obj
logger = _build_logger()
