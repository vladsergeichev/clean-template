import logging
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import Lifespan

from src.api.exceptions import exception_handlers
from src.api.routers import root_router
from src.di.container import build_container

logger = logging.getLogger(__name__)


class ExceptionLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware для логирования исключений с трейсбэками"""

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            logger.exception(
                f"Unhandled exception in {request.method} {request.url}: {exc}",
                extra={
                    "method": request.method,
                    "url": str(request.url),
                    "headers": dict(request.headers),
                    "query_params": dict(request.query_params),
                },
            )
            raise


def create_fastapi_app(lifespan: Lifespan[FastAPI] | None = None) -> FastAPI:
    """Создает и настраивает FastAPI приложение"""
    app = FastAPI(
        title="Clean Template API",
        description="Шаблон проекта с чистой архитектурой и аутентификацией",
        version="1.0.0",
        exception_handlers=exception_handlers,
        lifespan=lifespan,
    )

    # Добавляем middleware для логирования исключений
    app.add_middleware(ExceptionLoggingMiddleware)

    # Настраиваем DI контейнер
    container = build_container()
    setup_dishka(container=container, app=app)

    # Подключаем роутеры
    app.include_router(root_router)

    return app


def create_app() -> FastAPI:
    """Factory функция для создания FastAPI приложения с lifespan"""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        yield
        await app.state.dishka_container.close()

    return create_fastapi_app(lifespan=lifespan)
