from sqlmodel import SQLModel, Field, Relationship, Date
from pydantic import EmailStr
from typing import List, Optional


import uuid
import datetime


class Users(SQLModel, table=True):
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True
    )
    name: str
    email: EmailStr
    password: str

    expenses: List["Expenses"]=Relationship(back_populates="user")


class Expenses(SQLModel, table=True):
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True
    )
    amount: float
    category: str
    date: datetime.date

    user_id: uuid.UUID = Field(
        foreign_key="users.id",
        ondelete="CASCADE"
    )

    user: Optional[Users]=Relationship(back_populates="expenses")




