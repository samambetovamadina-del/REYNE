
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


# Общая схема услуги
class ServiceBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(gt=0)
    duration: int = Field(gt=0)
    image: Optional[str] = None


# Схема создания услуги
class ServiceCreate(ServiceBase):
    pass


# Схема отображения услуги
class ServiceResponse(ServiceBase):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# Схема изменения услуги
class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    duration: Optional[int] = Field(default=None, gt=0)
    image: Optional[str] = None
    is_active: Optional[bool] = None
