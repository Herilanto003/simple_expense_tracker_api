from pydantic import BaseModel, EmailStr
import uuid
import datetime

class UserSchema(BaseModel):
    name: str
    email: EmailStr

class UserReadSchema(UserSchema):
    id: uuid.UUID

class UserCreateSchema(UserSchema):
    password: str

class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str

class UserRegisterSchema(UserLoginSchema):
    name: str


# Schema for expenses
class ExpenseSchema(BaseModel):
    category: str
    amount: float
    date: datetime.date
    pass

class ExpenseReadSchema(ExpenseSchema):
    id: uuid.UUID
    pass

