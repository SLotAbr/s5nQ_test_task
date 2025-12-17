# from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ActivityCreate(BaseModel):
    title: str
    parent_id: Optional[int] = None


class ActivityRead(BaseModel):
    id: int
    title: str
    parent_id: Optional[int] = None


class ActivityPartialRead(BaseModel):
    id: int
    title: str


class ActivityPartialUpdate(BaseModel):
    title: Optional[str] = None
    parent_id: Optional[int] = None



class OrgCreate(BaseModel):
    title: str
    phones: str
    building_id: Optional[int] = None
    activity_ids: Optional[set[int]] = None


class OrgRead(BaseModel):
    id: int
    title: str
    phones: str
    building_id: Optional[int] = None
    activities: Optional[list[ActivityPartialRead]] = None


class OrgSearch(BaseModel):
    id: Optional[int] = None
    title: Optional[str] = None


class OrgPartialUpdate(BaseModel):
    title: Optional[str] = None
    phones: Optional[str] = None
    building_id: Optional[int] = None
    activity_ids: Optional[set[int]] = None



class BuildingCreate(BaseModel):
    address: str
    latitude: float
    longitude: float


class BuildingRead(BaseModel):
    id: int
    address: str
    latitude: float
    longitude: float
    orgs: Optional[list[OrgSearch]] = None


class BuildingPartialUpdate(BaseModel):
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class BuildingGeoSearch(BaseModel):
    latitude: float
    longitude: float
    square_size: float = Field(ge=0) # >= 0













