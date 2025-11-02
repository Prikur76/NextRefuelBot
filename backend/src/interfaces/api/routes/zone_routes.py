# src/interfaces/api/routes/zone_routes.py

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from core.config.container import get_container

container = get_container()

router = APIRouter(prefix="/zones", tags=["zones"])


class ZoneCreateRequest(BaseModel):
    name: str
    code: str


class ZoneResponse(BaseModel):
    id: int
    name: str
    code: str

    class Config:
        from_attributes = True


@router.get("/", response_model=list[ZoneResponse])
async def list_zones():
    """Получение списка зон"""
    # TODO: Реализовать получение зон
    raise HTTPException(status_code=501, detail="Not implemented")


@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
async def create_zone(zone_data: ZoneCreateRequest):
    """Создание новой зоны"""
    # TODO: Реализовать создание зоны
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/{zone_id}", response_model=ZoneResponse)
async def get_zone(zone_id: int):
    """Получение зоны по ID"""
    # TODO: Реализовать получение зоны
    raise HTTPException(status_code=501, detail="Not implemented")


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_zone(zone_id: int):
    """Удаление зоны"""
    # TODO: Реализовать удаление зоны
    raise HTTPException(status_code=501, detail="Not implemented")
