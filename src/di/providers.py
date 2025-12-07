from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth.use_cases import (
    LoginUseCase,
    LogoutUseCase,
    RefreshUseCase,
    RegisterUseCase,
)
from src.storages.database import async_session
from src.storages.refresh_token.storage import RefreshTokenStorage
from src.storages.user.storage import UserStorage


class DatabaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def db_session(self) -> AsyncIterator[AsyncSession]:
        async with async_session() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    @provide
    def user_storage(self, session: AsyncSession) -> UserStorage:
        return UserStorage(session=session)

    @provide
    def refresh_token_storage(self, session: AsyncSession) -> RefreshTokenStorage:
        return RefreshTokenStorage(session=session)


class UseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def register_use_case(
        self,
        user_storage: UserStorage,
        refresh_token_storage: RefreshTokenStorage,
    ) -> RegisterUseCase:
        return RegisterUseCase(
            user_storage=user_storage,
            refresh_token_storage=refresh_token_storage,
        )

    @provide
    def login_use_case(
        self,
        user_storage: UserStorage,
        refresh_token_storage: RefreshTokenStorage,
    ) -> LoginUseCase:
        return LoginUseCase(
            user_storage=user_storage,
            refresh_token_storage=refresh_token_storage,
        )

    @provide
    def refresh_use_case(
        self,
        user_storage: UserStorage,
        refresh_token_storage: RefreshTokenStorage,
    ) -> RefreshUseCase:
        return RefreshUseCase(
            user_storage=user_storage,
            refresh_token_storage=refresh_token_storage,
        )

    @provide
    def logout_use_case(
        self,
        refresh_token_storage: RefreshTokenStorage,
    ) -> LogoutUseCase:
        return LogoutUseCase(refresh_token_storage=refresh_token_storage)
