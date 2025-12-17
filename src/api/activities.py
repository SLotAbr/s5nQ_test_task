from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import selectinload
from src.database import get_async_session
from src.models import Activity, Organization
from src import schemas
from src.api.utils import pagination, get_activity_or_404
from collections.abc import Sequence


ActivitiesRouter = APIRouter()


@ActivitiesRouter.post("/", 
    response_model=schemas.ActivityRead, 
    status_code=status.HTTP_201_CREATED
)
async def activity_post(
    activity_create: schemas.ActivityCreate, 
    session: AsyncSession = Depends(get_async_session),
) -> Activity:
    """
    Создаёт новую деятельность и добавляет её в базу данных.
    
    Аргументы:
    
        * title (str): название создаваемой деятельности
        * parent_id (int, optional): id родительской деятельности
    """
    activity = Activity(**activity_create.dict())
    if (parent_id:= activity_create.dict()["parent_id"]):
        parent_activity = await get_activity_or_404(parent_id, session)
        if parent_activity.has_max_parents():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Maximum parent depth is reached"
            )
        else:
            activity.parent = parent_activity
    session.add(activity)
    await session.commit()
    return activity


@ActivitiesRouter.get("/", response_model=list[schemas.ActivityRead])
async def activity_list(
    pagination: tuple[int, int] = Depends(pagination),
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Activity]:
    """
    Возвращает список всех деятельностей из базы данных.
    
    Аргументы:
    
        * skip (int): число пропущенных объектов, элемент пагинации
        * limit (int): число возвращаемых объектов, элемент пагинации
    """
    skip, limit = pagination
    select_query = select(Activity).offset(skip).limit(limit)
    result = await session.execute(select_query)
    return result.scalars().all()


@ActivitiesRouter.get("/{id}", response_model=schemas.ActivityRead)
async def get_activity(
    activity: Activity = Depends(get_activity_or_404),
) -> Activity:
    """
    Возвращает деятельность с данным id.
    
    Аргументы:
    
        * id (int): идентификатор деятельности
    """
    return activity


@ActivitiesRouter.get("/strict_org_search/{id}", 
    response_model=list[schemas.OrgRead]
)
async def strict_org_search(
    activity: Activity = Depends(get_activity_or_404), 
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Organization]:
    """
    Возвращает список всех организаций, относящихся к указанному виду деятельности.
    
    Аргументы:
    
        * id (int): идентификатор деятельности
    """
    for org in activity.orgs:
        await session.refresh(org, ["activities"])
    return activity.orgs


@ActivitiesRouter.get("/recursive_org_search/{id}", 
    response_model=list[schemas.OrgRead]
)
async def recursive_org_search(
    activity: Activity = Depends(get_activity_or_404), 
    session: AsyncSession = Depends(get_async_session),
) -> Sequence[Organization]:
    """
    Возвращает список всех организаций, относящихся к указанному и ко всем дочерним видам деятельности.
    
    Аргументы:
    
        * id (int): идентификатор деятельности
    """
    subtree_orgs = []
    for a in activity.get_subtree():
        subtree_orgs.extend(a.orgs)
    return [org for i, org in enumerate(subtree_orgs) 
                if org not in subtree_orgs[:i]]


@ActivitiesRouter.patch("/{id}", response_model=schemas.ActivityRead)
async def patch_activity(
    activity_patch: schemas.ActivityPartialUpdate,
    activity: Activity = Depends(get_activity_or_404),
    session: AsyncSession = Depends(get_async_session),
) -> Activity:
    """
    Обновляет заданные поля деятельности с указанным id.
    
    Аргументы:
    
        * id (int): идентификатор деятельности
        * title (str, optional): новое название обновляемой деятельности
        * parent_id (int, optional): новый id родительской деятельности
    
    Данная конечная точка не предоставляет доступа к полю организаций.
    Если вы заинтересованы в изменении прикреплённых деятельностей, это
    возможно сделать через интерфейс организаций.
    """
    activity_patch_dict = activity_patch.dict(
        exclude_unset=True, 
        exclude={"parent_id"}
    )
    if (parent_id:= activity_patch.dict()["parent_id"]):
        parent_activity = await get_activity_or_404(parent_id, session)
        if parent_activity.has_max_parents():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Maximum parent depth is reached"
            )
        if parent_activity.parent_id == activity.id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Child Activity can't be assigned as a parent"
            )
        else:
            activity.parent = parent_activity
    for key, value in activity_patch_dict.items():
        setattr(activity, key, value)
    session.add(activity)
    await session.commit()
    return activity


@ActivitiesRouter.delete("/{id}", 
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_activity(
    activity: Activity = Depends(get_activity_or_404),
    session: AsyncSession = Depends(get_async_session),
):
    """
    Удаляет деятельность с данным id.
    
    Аргументы:
    
        * id (int): идентификатор деятельности
    """
    await session.delete(activity)
    await session.commit()





























