from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import selectinload
# from sqlalchemy.sql import and_
from src.database import get_async_session
from src.models import Building, Organization
from src import schemas
from src.api.utils import pagination, get_building_or_404
from collections.abc import Sequence
from typing import Annotated


BuildingsRouter = APIRouter()


@BuildingsRouter.post("/", 
    response_model=schemas.BuildingRead, 
    status_code=status.HTTP_201_CREATED
)
async def building_post(
    building_create: schemas.BuildingCreate, 
    session: AsyncSession = Depends(get_async_session),
) -> Building:
    """
    Создаёт новое здание и добавляет его в базу данных.
    
    Аргументы:
    
        * address (str): адрес здания
        * latitude (float): географические координаты: широта здания
        * longitude (float): географические координаты: долгота здания
    """
    creation_dict = building_create.dict()
    creation_dict.update(orgs = [])
    building = Building(**creation_dict)
    session.add(building)
    await session.commit()
    return building


@BuildingsRouter.get("/", response_model=list[schemas.BuildingRead])
async def building_list(
    pagination: tuple[int, int] = Depends(pagination),
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Building]:
    """
    Возвращает список всех зданий из базы данных.
    
    Аргументы:
    
        * skip (int): число пропущенных объектов, элемент пагинации
        * limit (int): число возвращаемых объектов, элемент пагинации
    """
    skip, limit = pagination
    select_query = select(Building).offset(skip).limit(limit)
    result = await session.execute(select_query)
    return result.scalars().all()


@BuildingsRouter.get("/{id}", response_model=schemas.BuildingRead)
async def get_building(
    building: Building = Depends(get_building_or_404),
) -> Building:
    """
    Возвращает здание с данным id.
    
    Аргументы:
    
        * id (int): идентификатор здания
    """
    return building


@BuildingsRouter.get("/housing_orgs/{id}", 
    response_model=list[schemas.OrgRead]
)
async def get_housing_orgs(
    building: Building = Depends(get_building_or_404), 
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Organization]:
    """
    Возвращает список всех организаций, находящихся в конкретном здании.
    
    Аргументы:
    
        * id (int): идентификатор здания
    """
    await session.refresh(building, ["orgs"])
    return building.orgs


@BuildingsRouter.get("/geosearch/", 
    response_model=list[schemas.BuildingRead]
)
async def building_geosearch(
    search_params: Annotated[schemas.BuildingGeoSearch, Query()],
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Building]:
    """
    Возвращает список организаций, которые находятся в заданной 
    прямоугольной области относительно указанной точки на карте.
    
    Аргументы:
    
        * latitude (float): географические координаты: широта точки
        * longitude (float): географические координаты: долгота точки
        * square_size (float): размер прямоугольной области
    """
    search_dict = search_params.dict()
    search_query = select(Building).filter(
        # X
        Building.latitude >= search_dict["latitude"] - search_dict["square_size"],
        Building.latitude <= search_dict["latitude"] + search_dict["square_size"],
        # Y
        Building.longitude >= search_dict["longitude"] - search_dict["square_size"],
        Building.longitude <= search_dict["longitude"] + search_dict["square_size"],
    )
    result = await session.execute(search_query)
    return result.scalars().all()


@BuildingsRouter.patch("/{id}", response_model=schemas.BuildingRead)
async def patch_building(
    building_patch: schemas.BuildingPartialUpdate,
    building: Building = Depends(get_building_or_404),
    session: AsyncSession = Depends(get_async_session),
) -> Building:
    """
    Обновляет заданные поля здания с указанным id.
    
    Аргументы:
    
        * id (int): идентификатор здания
        * address (str, optional): новый адрес здания
        * latitude (float, optional): новая широта здания
        * longitude (float, optional): новая долгота здания
    
    Данная конечная точка не предоставляет доступа к полю организаций.
    Если вы заинтересованы в изменении прикреплённых зданий, это
    возможно сделать через интерфейс организаций.
    """
    building_patch_dict = building_patch.dict(exclude_unset=True)
    for key, value in building_patch_dict.items():
        setattr(building, key, value)
    session.add(building)
    await session.commit()
    return building


@BuildingsRouter.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_building(
    building: Building = Depends(get_building_or_404),
    session: AsyncSession = Depends(get_async_session),
):
    """
    Удаляет здание с данным id.
    
    Аргументы:
    
        * id (int): идентификатор здания
    """
    await session.delete(building)
    await session.commit()










