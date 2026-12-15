"""
Logging setup. Called once from main.py so every module can simply do:

    logger = logging.getLogger(__name__)

and get consistent, timestamped output.
"""
import logging

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(level=level.upper(), format=LOG_FORMAT, force=True)
    # Uvicorn's per-request access log is noisy while learning; keep warnings only.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
