from pydantic import BaseModel, EmailStr
import uuid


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
