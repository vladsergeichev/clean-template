from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import TokenExpiredError
from src.storages.refresh_token.model import RefreshTokenModel


@dataclass
class RefreshTokenStorage:
    session: AsyncSession

    async def get_by_user_id(self, user_id: UUID) -> RefreshTokenModel | None:
        stmt = select(RefreshTokenModel).where(RefreshTokenModel.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshTokenModel:
        token = RefreshTokenModel(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(token)
        await self.session.flush()
        await self.session.refresh(token)
        return token

    async def update(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshTokenModel:
        token = await self.get_by_user_id(user_id)
        if not token:
            raise TokenExpiredError(f"Refresh токен для пользователя {user_id} не найден")

        token.token_hash = token_hash
        token.expires_at = expires_at
        await self.session.flush()
        await self.session.refresh(token)
        return token

    async def upsert(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshTokenModel:
        """Создает или обновляет refresh токен"""
        token = await self.get_by_user_id(user_id)
        if token:
            return await self.update(user_id, token_hash, expires_at)
        return await self.create(user_id, token_hash, expires_at)

    async def delete(self, user_id: UUID) -> None:
        token = await self.get_by_user_id(user_id)
        if token:
            await self.session.delete(token)
            await self.session.flush()
