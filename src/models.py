# from datetime import datetime
from typing import Optional
from sqlalchemy import ForeignKey, Integer, String, Float # DateTime, 

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Association(Base):
    __tablename__ = "association_table"
    left_id: Mapped[int] = mapped_column(
        ForeignKey("org.id"), primary_key=True
    )
    right_id: Mapped[int] = mapped_column(
        ForeignKey("activity.id"), primary_key=True
    )


class Organization(Base):
    __tablename__ = "org"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    phones: Mapped[str] = mapped_column(String(255), nullable=False)
    
    building_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("building.id")
    ) # , nullable=True, default=None
    building: Mapped[Optional["Building"]] = relationship(
        back_populates="orgs"
    )
    
    activities: Mapped[list["Activity"]] = relationship(
        secondary="association_table", back_populates="orgs", lazy="selectin"
    )


class Activity(Base):
    __tablename__ = "activity"
    
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    # nullable one2many (1parent, multiple children)
    parent_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("activity.id")
    ) # , nullable=True, default=None
    parent: Mapped[Optional["Activity"]] = relationship(
        back_populates="children", remote_side=[id], 
        lazy="selectin", join_depth=2
    )
    children: Mapped[list["Activity"]] = relationship(
        back_populates="parent", lazy="selectin", join_depth=2
    )
    
    orgs: Mapped[list["Organization"]] = relationship(
        secondary="association_table", back_populates="activities", 
        lazy="selectin"
    )
    
    # max depth is 3
    def has_max_parents(self):
        if self.parent is not None:
            return True if self.parent.parent is not None else False
        else:
            return False
    
    # max depth is 3
    def get_subtree(self):
        siblings = []
        for child in self.children:
            siblings.extend(child.children)
        return [self] + self.children + siblings


class Building(Base):
    __tablename__ = "building"
    
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    # one2many
    orgs: Mapped[list["Organization"]] = relationship(
        back_populates="building", lazy="selectin"
    )






























