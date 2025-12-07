from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from src.config.settings import settings
from src.core.auth.schemas import AuthResponse, LoginRequest, RefreshTokenPayload, RegisterRequest
from src.core.exceptions import (
    InvalidCredentialsError,
    TokenExpiredError,
    TokenInvalidError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from src.core.security import (
    create_tokens,
    get_password_hash,
    get_token_hash,
    verify_password,
    verify_token,
    verify_token_hash,
)
from src.core.use_case import UseCase
from src.storages.refresh_token.storage import RefreshTokenStorage
from src.storages.user.storage import UserStorage


@dataclass
class RegisterUseCase(UseCase):
    user_storage: UserStorage
    refresh_token_storage: RefreshTokenStorage

    async def execute(self, request: RegisterRequest) -> tuple[AuthResponse, str]:
        """Регистрирует нового пользователя и возвращает токены"""
        # Проверяем, существует ли пользователь с таким username
        existing_user = await self.user_storage.get_by_username(request.username)
        if existing_user:
            raise UserAlreadyExistsError(f"Пользователь с username '{request.username}' уже существует")

        # Проверяем, существует ли пользователь с таким email
        existing_email = await self.user_storage.get_by_email(request.email)
        if existing_email:
            raise UserAlreadyExistsError(f"Пользователь с email '{request.email}' уже существует")

        # Хешируем пароль
        hashed_password = get_password_hash(request.password)

        # Создаем пользователя
        user = await self.user_storage.create(
            username=request.username,
            email=request.email,
            hashed_password=hashed_password,
        )

        # Создаем токены
        access_token, refresh_token = create_tokens(user.id, user.username)

        # Сохраняем refresh токен в БД
        await self._save_refresh_token(user.id, refresh_token)

        return AuthResponse(access_token=access_token), refresh_token

    async def _save_refresh_token(self, user_id: UUID, refresh_token: str) -> None:
        """Сохраняет refresh токен в БД"""
        token_hash = get_token_hash(refresh_token)
        expires_at = datetime.now(UTC) + timedelta(days=settings.SECURITY.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.refresh_token_storage.create(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )


@dataclass
class LoginUseCase(UseCase):
    user_storage: UserStorage
    refresh_token_storage: RefreshTokenStorage

    async def execute(self, request: LoginRequest) -> tuple[AuthResponse, str]:
        """Авторизует пользователя и возвращает токены"""
        # Получаем пользователя
        user = await self.user_storage.get_by_username(request.username)
        if not user:
            raise InvalidCredentialsError()

        # Проверяем пароль
        if not verify_password(request.password, user.hashed_password):
            raise InvalidCredentialsError()

        # Проверяем, активен ли пользователь
        if not user.is_active:
            raise InvalidCredentialsError("Пользователь неактивен")

        # Создаем токены
        access_token, refresh_token = create_tokens(user.id, user.username)

        # Сохраняем или обновляем refresh токен в БД
        await self._upsert_refresh_token(user.id, refresh_token)

        return AuthResponse(access_token=access_token), refresh_token

    async def _upsert_refresh_token(self, user_id: UUID, refresh_token: str) -> None:
        """Сохраняет или обновляет refresh токен в БД"""
        token_hash = get_token_hash(refresh_token)
        expires_at = datetime.now(UTC) + timedelta(days=settings.SECURITY.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.refresh_token_storage.upsert(user_id, token_hash, expires_at)


@dataclass
class RefreshUseCase(UseCase):
    user_storage: UserStorage
    refresh_token_storage: RefreshTokenStorage

    async def execute(self, refresh_token: str) -> AuthResponse:
        """Обновляет access токен по refresh токену"""
        # Проверяем refresh токен
        payload = verify_token(refresh_token, token_type="refresh")
        if not isinstance(payload, RefreshTokenPayload):
            raise TokenInvalidError()

        user_id = payload.user_id_uuid

        # Получаем пользователя
        user = await self.user_storage.get_by_id(user_id)
        if not user:
            raise UserNotFoundError()

        # Проверяем, существует ли токен в БД
        db_token = await self.refresh_token_storage.get_by_user_id(user_id)
        if not db_token:
            raise TokenExpiredError("Refresh токен не найден или истек")

        # Проверяем соответствие хеша токена
        if not verify_token_hash(refresh_token, db_token.token_hash):
            raise TokenInvalidError()

        # Проверяем, не истек ли токен
        if db_token.expires_at < datetime.now(UTC):
            raise TokenExpiredError()

        # Создаем новый access токен
        access_token, _ = create_tokens(user.id, user.username)
        return AuthResponse(access_token=access_token)


@dataclass
class LogoutUseCase(UseCase):
    refresh_token_storage: RefreshTokenStorage

    async def execute(self, refresh_token: str | None) -> None:
        """Удаляет refresh токен пользователя"""
        if not refresh_token:
            return

        # Проверяем токен
        payload = verify_token(refresh_token, token_type="refresh")
        if payload and isinstance(payload, RefreshTokenPayload):
            await self.refresh_token_storage.delete(payload.user_id_uuid)
