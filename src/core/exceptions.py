from fastapi import status


class DomainError(Exception):
    """Базовое исключение доменного слоя"""

    message: str = "Произошла ошибка"
    status_code: int = status.HTTP_400_BAD_REQUEST
    headers: dict[str, str] | None = None

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)


class UserAlreadyExistsError(DomainError):
    message = "Пользователь уже существует"
    status_code = status.HTTP_409_CONFLICT


class InvalidCredentialsError(DomainError):
    message = "Неверный username или пароль"
    status_code = status.HTTP_401_UNAUTHORIZED


class UserNotFoundError(DomainError):
    message = "Пользователь не найден"
    status_code = status.HTTP_404_NOT_FOUND


class TokenInvalidError(DomainError):
    message = "Невалидный токен"
    status_code = status.HTTP_401_UNAUTHORIZED


class TokenExpiredError(DomainError):
    message = "Токен истек"
    status_code = status.HTTP_401_UNAUTHORIZED
