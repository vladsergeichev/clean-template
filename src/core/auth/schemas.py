from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username пользователя")
    password: str = Field(..., min_length=6, max_length=100, description="Пароль пользователя")
    email: EmailStr = Field(..., max_length=255, description="Email пользователя")


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LogoutResponse(BaseModel):
    message: str


class TokenPayload(BaseModel):
    """Базовая схема payload токена"""

    user_id: str = Field(..., description="ID пользователя в виде строки")
    type: str = Field(..., description="Тип токена: access или refresh")
    exp: datetime = Field(..., description="Время истечения токена")

    @property
    def user_id_uuid(self) -> UUID:
        """Возвращает user_id как UUID"""
        return UUID(self.user_id)


class AccessTokenPayload(TokenPayload):
    """Схема payload access токена"""

    username: str = Field(..., description="Username пользователя")
    type: str = Field(default="access", description="Тип токена")


class RefreshTokenPayload(TokenPayload):
    """Схема payload refresh токена"""

    type: str = Field(default="refresh", description="Тип токена")
