from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.core.exceptions import DomainError


async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Обработчик ошибок валидации запроса"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": exc.errors()},
    )


async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
    """Универсальный обработчик доменных ошибок"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc)},
        headers=exc.headers,
    )


async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
    """Обработчик ValueError"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": str(exc)},
    )


async def internal_server_error_handler(_: Request, exc: Exception) -> JSONResponse:
    """Обработчик внутренних ошибок сервера"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "INTERNAL SERVER ERROR"},
    )


exception_handlers = {
    RequestValidationError: validation_exception_handler,
    ValueError: value_error_handler,
    DomainError: domain_error_handler,
    status.HTTP_500_INTERNAL_SERVER_ERROR: internal_server_error_handler,
}
