import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import ValidationError

from src.config.settings import settings
from src.core.auth.schemas import AccessTokenPayload, RefreshTokenPayload, TokenPayload

# Подавляем предупреждение от passlib о версии bcrypt
logging.getLogger("passlib.handlers.bcrypt").setLevel(logging.ERROR)

# Настройки хеширования паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Хеширует пароль"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Создает access токен"""
    to_encode = data.copy()
    to_encode["type"] = "access"
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.SECURITY.ACCESS_TOKEN_EXPIRE_MINUTES)

    # JWT ожидает timestamp (int), а не datetime
    to_encode.update({"exp": int(expire.timestamp())})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECURITY.SECRET_KEY.get_secret_value(),
        algorithm=settings.SECURITY.ALGORITHM,
    )
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Создает refresh токен"""
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(days=settings.SECURITY.REFRESH_TOKEN_EXPIRE_DAYS)
    # JWT ожидает timestamp (int), а не datetime
    to_encode.update({"exp": int(expire.timestamp()), "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECURITY.SECRET_KEY.get_secret_value(),
        algorithm=settings.SECURITY.ALGORITHM,
    )
    return encoded_jwt


def verify_token(token: str, token_type: str | None = None) -> TokenPayload | None:
    """Проверяет токен и возвращает данные в виде Pydantic-схемы"""
    try:
        payload_dict = jwt.decode(
            token,
            settings.SECURITY.SECRET_KEY.get_secret_value(),
            algorithms=[settings.SECURITY.ALGORITHM],
        )

        # Преобразуем exp из timestamp (int) в datetime
        if "exp" in payload_dict and isinstance(payload_dict["exp"], (int, float)):
            payload_dict["exp"] = datetime.fromtimestamp(payload_dict["exp"], tz=UTC)

        # Определяем тип токена
        token_type_from_payload = payload_dict.get("type", token_type or "access")

        # Создаем соответствующую схему
        if token_type_from_payload == "access":
            return AccessTokenPayload(**payload_dict)
        elif token_type_from_payload == "refresh":
            return RefreshTokenPayload(**payload_dict)
        return TokenPayload(**payload_dict)
    except (JWTError, ValidationError, ValueError, TypeError):
        return None


def get_token_hash(token: str) -> str:
    """Создает хеш токена для хранения в БД"""
    return pwd_context.hash(token)


def verify_token_hash(token: str, token_hash: str) -> bool:
    """Проверяет соответствие токена его хешу"""
    return pwd_context.verify(token, token_hash)


def create_tokens(user_id: UUID, username: str) -> tuple[str, str]:
    """Создает access и refresh токены"""
    access_token = create_access_token(data={"user_id": str(user_id), "username": username})
    refresh_token = create_refresh_token(data={"user_id": str(user_id)})
    return access_token, refresh_token
