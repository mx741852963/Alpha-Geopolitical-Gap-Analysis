"""The purpose of this file is to create a program log and track errors."""

import logging

from ..utils.path_helper import resource_path


def setup_logging() -> None:
    """Configure application-wide logging.

    Creates a 'logs' directory (inside user AppData on Windows or current
    working directory otherwise) and writes all INFO-level logs to
    'my_app.log' with a timestamp and component name.

    Returns:
        None
    """
    log_dir = resource_path("logs", write=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "my_app.log"
    logging.basicConfig(
        level=logging.INFO,
        format="(%(asctime)s) - %(name)s - %(levelname)s - %(message)s",
        datefmt="%d-%B-%Y %H:%M:%S",
        handlers=[
            logging.FileHandler(
                log_file,
                mode="a",
                encoding="utf-8",
            ),
        ],
    )
