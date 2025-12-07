from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, Response

from src.api.auth.helpers import delete_refresh_cookie, set_refresh_cookie
from src.api.dependencies import get_refresh_token, get_refresh_token_optional
from src.core.auth.schemas import AuthResponse, LoginRequest, LogoutResponse, RegisterRequest
from src.core.auth.use_cases import LoginUseCase, LogoutUseCase, RefreshUseCase, RegisterUseCase

router = APIRouter(prefix="/auth", route_class=DishkaRoute, tags=["Аутентификация"])


@router.post("/register", response_model=AuthResponse)
async def register(
    user_data: RegisterRequest,
    response: Response,
    use_case: FromDishka[RegisterUseCase],
) -> AuthResponse:
    """Регистрация нового пользователя"""
    auth_response, refresh_token = await use_case.execute(user_data)
    set_refresh_cookie(refresh_token, response)
    return auth_response


@router.post("/login", response_model=AuthResponse)
async def login(
    user_data: LoginRequest,
    response: Response,
    use_case: FromDishka[LoginUseCase],
) -> AuthResponse:
    """Вход пользователя"""
    auth_response, refresh_token = await use_case.execute(user_data)
    set_refresh_cookie(refresh_token, response)
    return auth_response


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    use_case: FromDishka[RefreshUseCase],
    refresh_token: str = Depends(get_refresh_token),
) -> AuthResponse:
    """Обновление access токена"""
    return await use_case.execute(refresh_token)


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    response: Response,
    use_case: FromDishka[LogoutUseCase],
    refresh_token: str | None = Depends(get_refresh_token_optional),
) -> LogoutResponse:
    """Выход пользователя"""
    await use_case.execute(refresh_token)
    delete_refresh_cookie(response)
    return LogoutResponse(message="Успешный выход из системы")
