# src/interfaces/api/routes/auth_routes.py

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException
import jwt
from pydantic import BaseModel

from core.config.settings import settings
from core.config.container import get_container

container = get_container()

router = APIRouter(prefix="/auth", tags=["authentication"])


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest):
    """Аутентификация пользователя"""
    from core.config.container import container
    user_repo = container.repositories.user_repository()

    # Проверяем пользователя
    user = await user_repo.get_by_username(credentials.username)
    if not user:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    # Проверяем пароль
    valid_password = await user_repo.verify_password(credentials.username, credentials.password)
    if not valid_password:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    # Создаем JWT токен
    expire = datetime.now(timezone.utc) + timedelta(hours=12)
    token_data = {
        "sub": str(user.user_id),
        "exp": expire,
        "username": user.username,
        "role": user.role
    }

    token = jwt.encode(
        token_data,
        settings.api.jwt_secret.get_secret_value(),
        algorithm=settings.api.algorithm
    )

    return TokenResponse(
        access_token=token,
        expires_in=43200  # 12 часов в секундах
    )


@router.post("/refresh")
async def refresh_token():
    """Обновление JWT токена"""
    # TODO: Реализовать обновление токена
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/me")
async def get_current_user_info():
    """Получение информации о текущем пользователе"""
    # TODO: Реализовать получение информации о пользователе
    raise HTTPException(status_code=501, detail="Not implemented")
