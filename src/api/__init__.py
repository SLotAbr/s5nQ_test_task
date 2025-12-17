from fastapi import APIRouter
from .activities import ActivitiesRouter
from .organizations import OrgsRouter
from .buildings import BuildingsRouter


router = APIRouter()
router.include_router(
    ActivitiesRouter, prefix="/activities", tags=["activities"]
)
router.include_router(
    OrgsRouter, prefix="/orgs", tags=["organizations"]
)
router.include_router(
    BuildingsRouter, prefix="/buildings", tags=["buildings"]
)

