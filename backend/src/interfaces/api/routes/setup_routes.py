from fastapi import APIRouter, Depends, HTTPException

from application.dto.user_create_dto import UserCreateDTO
from core.config.container import get_container


router = APIRouter(tags=["setup"])


@router.post("/setup/first-admin")
async def create_first_admin(user_data: UserCreateDTO):
    """
    Создание первого администратора системы
    Работает только когда в системе нет пользователей
    """
    container = get_container()
    user_repo = container.repositories.user_repository()
    
    try:
        # Проверяем, есть ли пользователи
        users_count = await user_repo.get_count()
        if users_count > 0:
            raise HTTPException(
                status_code=400,
                detail="Система уже настроена. Используйте обычную регистрацию."
            )
        
        # Форсируем роль главного администратора
        user_data.role = "main"
        
        # Создаем пользователя
        command = container.commands.create_user_command()
        user = await command.execute(user_data)
        
        return {
            "message": "Главный администратор создан успешно",
            "user_id": getattr(user, 'id', 'N/A'),
            "username": user.username
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")
