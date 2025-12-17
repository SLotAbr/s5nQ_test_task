from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import selectinload
from src.database import get_async_session
from src.models import Organization
from src import schemas
from src.api.utils import pagination, get_building_or_404, get_org_or_404, get_activity_or_404
from collections.abc import Sequence
from typing import Annotated


OrgsRouter = APIRouter()


@OrgsRouter.post("/", 
    response_model=schemas.OrgRead, 
    status_code=status.HTTP_201_CREATED
)
async def org_post(
    org_create: schemas.OrgCreate, 
    session: AsyncSession = Depends(get_async_session),
) -> Organization:
    """
    Создаёт новую организацию и добавляет её в базу данных.
    
    Аргументы:
    
        * title (str): название создаваемой организации
        * phones (str): телефоны создаваемой организации (указываются через запятую)
        * building_id (int, optional): идентификатор здания регистрации организации
        * activity_ids (list[int], optional): идентификаторы деятельностей организации
    """
    org = Organization(**org_create.dict(exclude={"activity_ids"}))
    if (id:= org_create.dict()["building_id"]):
        building = await get_building_or_404(id, session)
        org.building = building
    if (activity_ids:= org_create.dict()["activity_ids"]):
        for id in activity_ids:
            activity = await get_activity_or_404(id, session)
            org.activities.append(activity)
    else:
        org.activities = []
    session.add(org)
    await session.commit()
    return org


@OrgsRouter.get("/list", response_model=list[schemas.OrgRead])
async def org_list(
    pagination: tuple[int, int] = Depends(pagination),
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Organization]:
    """
    Возвращает список всех организаций из базы данных.
    
    Аргументы:
    
        * skip (int): число пропущенных объектов, элемент пагинации
        * limit (int): число возвращаемых объектов, элемент пагинации
    """
    skip, limit = pagination
    select_query = select(Organization).offset(skip).limit(limit)
    result = await session.execute(select_query)
    return result.scalars().all()


@OrgsRouter.get("/", response_model=schemas.OrgRead)
async def get_org(
    search_query: Annotated[schemas.OrgSearch, Query()],
    session: AsyncSession = Depends(get_async_session),
) -> Organization:
    """
    Поиск организации по идентификатору или названию.
    
    Аргументы:
    
        * id (int, optional): идентификатор искомой организации
        * title (str, optional): название искомой организации
    """
    if not (search_dict := search_query.dict(exclude_unset=True)):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
    select_query = select(Organization).filter_by(**search_dict)
    result = await session.execute(select_query)
    org = result.scalar_one_or_none()
    if org is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    await session.refresh(org, ["activities"])
    return org


@OrgsRouter.patch("/{id}", response_model=schemas.OrgRead)
async def patch_org(
    org_patch: schemas.OrgPartialUpdate,
    org: Organization = Depends(get_org_or_404),
    session: AsyncSession = Depends(get_async_session),
) -> Organization:
    """
    Обновляет заданные поля организации с указанным id.
    
    Аргументы:
    
        * id (int): идентификатор организации
        * title (str, optional): новое название организации
        * phones (str, optional): новые телефоны организации (указываются через запятую)
        * building_id (int, optional): идентификатор нового здания регистрации организации
        * activity_ids (list[int], optional): идентификаторы новых деятельностей организации (полностью переписывают старые)
    """
    org_patch_dict = org_patch.dict(
        exclude_unset=True, 
        exclude={"building_id", "activity_ids"}
    )
    if (id:= org_patch.dict()["building_id"]):
        building = await get_building_or_404(id, session)
        org.building = building
    if (activity_ids:= org_patch.dict()["activity_ids"]):
        activities = []
        for id in activity_ids:
            activity = await get_activity_or_404(id, session)
            activities.append(activity)
        org.activities = activities
    for key, value in org_patch_dict.items():
        setattr(org, key, value)
    session.add(org)
    await session.commit()
    return org


@OrgsRouter.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_org(
    org: Organization = Depends(get_org_or_404),
    session: AsyncSession = Depends(get_async_session),
):
    """
    Удаляет организацию с данным id.
    
    Аргументы:
    
        * id (int): идентификатор организации
    """
    await session.delete(org)
    await session.commit()

















