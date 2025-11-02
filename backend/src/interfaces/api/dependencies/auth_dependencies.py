# src/interfaces/api/dependencies/auth_dependencies.py

import jwt
from typing import Optional

from fastapi import Depends, Header, HTTPException, status

from core.config.settings import settings
from core.config.container import get_container


container = get_container()


async def get_current_user(
    authorization: str = Header(...)
):
    """Зависимость для получения текущего пользователя из JWT токена"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme"
        )

    token = authorization[7:]  # Remove "Bearer " prefix

    try:
        payload = jwt.decode(
            token,
            settings.api.jwt_secret.get_secret_value(),
            algorithms=[settings.api.algorithm]
        )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )

        user_repo = container.repositories.user_repository()
        user = await user_repo.get_by_id(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        return user

    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


def require_superuser(
    x_tg_id: Optional[str] = Header(None),
    x_api_key: Optional[str] = Header(None)
):
    """Зависимость для проверки прав суперпользователя"""
    # Проверка API ключа
    if settings.api.api_key.get_secret_value() and x_api_key != settings.api.api_key.get_secret_value():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )

    # Проверка Telegram ID
    if not x_tg_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-TG-ID header required"
        )

    try:
        telegram_id = int(x_tg_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-TG-ID must be integer"
        )

    if not settings.is_superuser(telegram_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a superuser"
        )

    return telegram_id


async def get_current_active_user(
    current_user=Depends(get_current_user)
):
    """Зависимость для получения активного пользователя"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user
