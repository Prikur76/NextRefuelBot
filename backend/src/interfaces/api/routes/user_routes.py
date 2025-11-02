# src/interfaces/api/routes/user_routes.py

from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

from application.commands.create_user_command import CreateUserCommand
from application.dto.user_create_dto import UserCreateDTO
from core.config.container import get_container


container = get_container()


router = APIRouter(prefix="/users", tags=["users"])


class UserResponse(BaseModel):
    id: str
    telegram_id: Optional[int]
    username: Optional[str]
    full_name: Optional[str]
    role: str
    email: Optional[str]
    zone_id: Optional[int]
    region_id: Optional[int]
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


class UserCreateRequest(BaseModel):
    telegram_id: int
    username: Optional[str]
    full_name: Optional[str]
    role: str = "staff"
    email: Optional[EmailStr] = None
    zone_id: Optional[int] = None
    region_id: Optional[int] = None


class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    email: Optional[EmailStr] = None
    zone_id: Optional[int] = None
    region_id: Optional[int] = None
    is_active: Optional[bool] = None


@router.get("/", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True
):
    """Получение списка пользователей"""
    user_repo = container.repositories.user_repository()
    users = await user_repo.get_all()

    if active_only:
        users = [user for user in users if user.is_active]

    # Применяем пагинацию
    users = users[skip:skip + limit]

    return [
        UserResponse(
            id=str(user.user_id),
            telegram_id=user.telegram_id,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            email=user.email,
            zone_id=user.zone_id,
            region_id=user.region_id,
            is_active=user.is_active,
            created_at=user.created_at.isoformat()
        )
        for user in users
    ]


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreateRequest):
    """Создание нового пользователя"""
    command: CreateUserCommand = container.commands.create_user_command()

    try:
        user_dto = UserCreateDTO(
            telegram_id=user_data.telegram_id,
            username=user_data.username,
            full_name=user_data.full_name,
            role=user_data.role,
            email=user_data.email,
            zone_id=user_data.zone_id,
            region_id=user_data.region_id
        )

        user = await command.execute(user_dto)

        return UserResponse(
            id=str(user.user_id),
            telegram_id=user.telegram_id,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            email=user.email,
            zone_id=user.zone_id,
            region_id=user.region_id,
            is_active=user.is_active,
            created_at=user.created_at.isoformat()
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """Получение пользователя по ID"""
    user_repo = container.repositories.user_repository()
    user = await user_repo.get_by_id(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return UserResponse(
        id=str(user.user_id),
        telegram_id=user.telegram_id,
        username=user.username,
        full_name=user.full_name,
        role=user.role,
        email=user.email,
        zone_id=user.zone_id,
        region_id=user.region_id,
        is_active=user.is_active,
        created_at=user.created_at.isoformat()
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, user_data: UserUpdateRequest):
    """Обновление пользователя"""
    # TODO: Реализовать обновление пользователя
    raise HTTPException(status_code=501, detail="Not implemented")


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str):
    """Удаление пользователя"""
    user_repo = container.repositories.user_repository()
    success = await user_repo.delete(user_id)

    if not success:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
