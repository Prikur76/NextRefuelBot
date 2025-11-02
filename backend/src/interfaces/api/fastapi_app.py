# src/interfaces/api/fastapi_app.py

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from .routes.auth_routes import router as auth_router
from .routes.car_routes import router as cars_router
from .routes.fuel_routes import router as fuel_router
from .routes.region_routes import router as regions_router
from .routes.user_routes import router as users_router
from .routes.setup_routes import router as setup_router
from .routes.zone_routes import router as zones_router
from core.config.database import db_manager
from core.config.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Инициализация FastAPI приложения")

    # Инициализация базы данных
    db_manager.init_database()
    await db_manager.create_tables()
    logger.info("✅ База данных инициализирована")

    yield  # Приложение работает

    # Shutdown
    logger.info("🛑 Завершение работы FastAPI приложения")
    await db_manager.close_database()


def create_fastapi_app() -> FastAPI:
    """Создание и настройка FastAPI приложения"""

    app = FastAPI(
        title=settings.name,
        description="API для системы учета заправок NextRefuelBot",
        version=settings.version,
        docs_url="/docs" if not settings.debug else None,
        redoc_url="/redoc" if not settings.debug else None,
        lifespan=lifespan
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",      # React dev server
            "http://127.0.0.1:3000",
        ] if settings.debug else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Глобальный обработчик ошибок
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        logger.error(f"Необработанная ошибка: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Внутренняя ошибка сервера"}
        )

    # Serve frontend_settings.json at root + path for nginx proxy
    @app.get("/frontend_settings.json", include_in_schema=False)
    def frontend_settings():
        # Allow override via env var FRONTEND_SETTINGS_BACKEND_URL for dockerized setups
        backend_url = os.environ.get("FRONTEND_SETTINGS_BACKEND_URL", "http://127.0.0.1:8000")
        payload = {"backendBaseUrl": backend_url}
        return payload

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Проверка здоровья приложения"""
        db_healthy = await db_manager.health_check()
        status = "healthy" if db_healthy else "unhealthy"

        return {
            "status": status,
            "service": settings.name,
            "version": settings.version,
            "database": "connected" if db_healthy else "disconnected"
        }

    # Подключаем роутеры
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    app.include_router(setup_router, prefix="/api/v1")
    app.include_router(fuel_router, prefix="/api/v1")
    app.include_router(cars_router, prefix="/api/v1")    
    app.include_router(zones_router, prefix="/api/v1")
    app.include_router(regions_router, prefix="/api/v1")

    logger.info("✅ FastAPI приложение сконфигурировано")
    return app


# Глобальный экземпляр приложения
app = create_fastapi_app()
