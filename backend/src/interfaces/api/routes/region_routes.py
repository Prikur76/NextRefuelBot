# src/interfaces/api/routes/region_routes.py

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from application.queries.region_queries import GetUserAccessibleRegionsQuery
from domain.entities.user_entity import UserEntity
from interfaces.api.dependencies.auth_dependencies import get_current_user
from core.config.container import get_container

container = get_container()

router = APIRouter(prefix="/regions", tags=["regions"])


class RegionCreateRequest(BaseModel):
    name: str
    code: str
    zone_id: Optional[int] = None


class RegionResponse(BaseModel):
    id: int
    name: str
    code: str
    zone_id: Optional[int]

    class Config:
        from_attributes = True


@router.get("/", response_model=list[RegionResponse])
async def list_regions():
    """Получение списка регионов"""
    # TODO: Реализовать получение регионов
    raise HTTPException(status_code=501, detail="Not implemented")


@router.post("/", response_model=RegionResponse, status_code=status.HTTP_201_CREATED)
async def create_region(region_data: RegionCreateRequest):
    """Создание нового региона"""
    # TODO: Реализовать создание региона
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/my")
async def get_accessible_regions(current_user: UserEntity = Depends(get_current_user)):
    """Получение регионов, доступных текущему пользователю"""
    query: GetUserAccessibleRegionsQuery = container.queries.get_user_accessible_regions_query()
    regions = await query.execute(current_user)

    return {
        "regions": [
            {
                "id": region.id,
                "name": region.name,
                "code": region.code,
                "zone_id": region.zone_id
            }
            for region in regions
        ]
    }


@router.get("/{region_id}", response_model=RegionResponse)
async def get_region(region_id: int):
    """Получение региона по ID"""
    # TODO: Реализовать получение региона
    raise HTTPException(status_code=501, detail="Not implemented")


@router.delete("/{region_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_region(region_id: int):
    """Удаление региона"""
    # TODO: Реализовать удаление региона
    raise HTTPException(status_code=501, detail="Not implemented")
