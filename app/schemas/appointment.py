
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


# Создание записи
class AppointmentCreate(BaseModel):
    client_name: str
    phone: str
    service_id: int
    appointment_date: datetime
    comment: Optional[str] = None


# Изменение статуса записи
class AppointmentUpdate(BaseModel):
    status: str


# Отображение записи
class AppointmentResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    client_name: str
    phone: str
    service_id: int
    service_name: Optional[str] = None
    appointment_date: datetime
    comment: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
