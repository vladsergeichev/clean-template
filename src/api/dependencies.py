from fastapi import Request

from src.core.exceptions import TokenInvalidError


async def get_refresh_token(request: Request) -> str:
    """Получает refresh токен из cookies"""
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise TokenInvalidError("Refresh токен не предоставлен")
    return refresh_token


async def get_refresh_token_optional(request: Request) -> str | None:
    """Получает refresh токен из cookies (опционально)"""
    return request.cookies.get("refresh_token")
