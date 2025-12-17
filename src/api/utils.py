from fastapi import Depends, Query, status, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_session
from src.models import Building, Organization, Activity
from src.config import config


async def pagination(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=0)
) -> tuple[int, int]:
    capped_limit = min(config.PAGINATION_LIMIT, limit)
    return (skip, capped_limit)


async def get_building_or_404(
    id: int, session: AsyncSession = Depends(get_async_session)
) -> Building:
    building = await session.get(Building, id)
    if building is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Building with given id is not found"
        )
    return building


async def get_org_or_404(
    id: int | None = 0, session: AsyncSession = Depends(get_async_session)
) -> Organization:
    select_query = select(Organization).where(Organization.id == id)
    result = await session.execute(select_query)
    org = result.scalar_one_or_none()
    if org is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization with given id is not found"
        )
    return org


async def get_activity_or_404(
    id: int, session: AsyncSession = Depends(get_async_session)
) -> Activity:
    select_query = select(Activity).where(Activity.id == id)
    result = await session.execute(select_query)
    activity = result.scalar_one_or_none()
    if activity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity with given id is not found"
        )
    return activity







