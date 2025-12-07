import logging

import uvicorn

from src.api.app import create_app
from src.config.settings import settings
from src.migrations.commands import migrate

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=settings.APP.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Для запуска через uvicorn напрямую
app = create_app()


def start_service() -> None:
    try:
        migrate(revision="heads", db_url=settings.DATABASE.URL.get_secret_value())
        logger.info("Миграции БД выполнены успешно")
    except Exception as e:
        logger.warning(f"Не удалось выполнить миграции БД: {e}. Приложение запускается без миграций.")

    uvicorn.run(
        "src.main:app",
        host=settings.APP.HOST,
        port=settings.APP.PORT,
        reload=True,
        log_level=settings.APP.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    start_service()
