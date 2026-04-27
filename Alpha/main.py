from app.controllers.app_controllers import (
    AppController,
)
from app.utils.logger_config import setup_logging

if __name__ == "__main__":
    setup_logging()
    controller = AppController()
    controller.start()
