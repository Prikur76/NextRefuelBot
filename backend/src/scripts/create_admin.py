#!/usr/bin/env python3
"""
CLI команда для создания главного администратора
Запуск: python scripts/create_admin.py
"""
import asyncio
import getpass
import sys
import os

# Добавляем путь к src в PYTHONPATH
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.config.container import get_container
from application.dto.user_create_dto import UserCreateDTO


async def create_superuser():
    """Интерактивное создание главного администратора"""
    print("🎯 Создание главного администратора NextRefuel")
    print("=" * 50)
    
    # Ввод данных
    username = input("Логин: ").strip()
    if not username:
        print("❌ Логин обязателен!")
        return
    
    full_name = input("Полное имя: ").strip() or "Администратор"
    email = input("Email: ").strip() or f"{username}@txnxt.ru"
    
    while True:
        password = getpass.getpass("Пароль: ")
        password_confirm = getpass.getpass("Повторите пароль: ")
        
        if password == password_confirm:
            if len(password) >= 6:
                break
            print("❌ Пароль должен быть не менее 6 символов")
        else:
            print("❌ Пароли не совпадают")
    
    # Создание DTO
    try:
        user_data = UserCreateDTO(
            telegram_id=000000000,  # Специальный ID для веб-администратора
            username=username,
            full_name=full_name,
            role="main",
            email=email,
            password=password,
            zone_id=None,
            region_id=None
        )
    except ValueError as e:
        print(f"❌ Ошибка валидации: {e}")
        return
    
    # Выполнение команды
    try:
        container = get_container()
        command = container.commands.create_user_command()
        
        user = await command.execute(user_data)
        
        print(f"\n✅ Главный администратор создан!")
        print(f"   👤 ID: {getattr(user, 'id', 'N/A')}")
        print(f"   📛 Имя: {user.full_name}")
        print(f"   🔑 Логин: {user.username}")
        print(f"   📧 Email: {user.email}")
        print(f"   🎯 Роль: {user.role}")
        print(f"\n⚠️  Сохраните данные для входа!")
        
    except ValueError as e:
        print(f"❌ Ошибка: {e}")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")


if __name__ == "__main__":
    asyncio.run(create_superuser())
