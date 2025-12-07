from fastapi import Response

from src.config.settings import settings


def set_refresh_cookie(refresh_token: str, response: Response) -> None:
    """Устанавливает refresh токен в cookie"""
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=settings.SECURITY.HTTP_ONLY,
        secure=settings.SECURITY.SECURE_COOKIES,
        samesite=settings.SECURITY.SAME_SITE_COOKIES,
        max_age=settings.SECURITY.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/",
        domain=settings.SECURITY.DOMAIN,
    )


def delete_refresh_cookie(response: Response) -> None:
    """Удаляет refresh токен из cookie"""
    response.delete_cookie(
        key="refresh_token",
        path="/",
        domain=settings.SECURITY.DOMAIN,
    )
