
from pydantic import BaseModel, ConfigDict
from datetime import datetime


# Общая схема пользователя
class UserBase(BaseModel):
    name: str
    email: str


# Схема для регистрации
class UserCreate(UserBase):
    password: str


# Схема для отображения пользователя
class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
