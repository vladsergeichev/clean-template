from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.storages.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="Username")
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, comment="Email")
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False, comment="Хеш пароля")
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False, comment="Активен ли пользователь")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    repr_cols = ("id", "username", "email")
