from sqlalchemy.exc import SQLAlchemyError
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.service import Service
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentResponse,
    AppointmentUpdate
)
from app.schemas.user import UserResponse
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# Главная информация панели администратора
@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    return {
        "users_count": db.query(User).count(),
        "services_count": db.query(Service).count(),
        "appointments_count": db.query(Appointment).count(),
        "pending_appointments": db.query(Appointment).filter(
            Appointment.status == "pending"
        ).count(),
        "confirmed_appointments": db.query(Appointment).filter(
            Appointment.status == "confirmed"
        ).count()
    }


# Получение списка пользователей
@router.get("/users", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    return db.query(User).order_by(User.id.desc()).all()


#
# Получение всех записей
@router.get("/appointments", response_model=list[AppointmentResponse])
def get_all_appointments(
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    appointments = db.query(Appointment).order_by(
        Appointment.appointment_date.desc()
    ).all()

    result = []

    for appointment in appointments:
        result.append({
            "id": appointment.id,
            "user_id": appointment.user_id,
            "client_name": appointment.client_name,
            "phone": appointment.phone,
            "service_id": appointment.service_id,
            "service_name": appointment.service.name if appointment.service else None,
            "appointment_date": appointment.appointment_date,
            "comment": appointment.comment,
            "status": appointment.status,
            "created_at": appointment.created_at
        })

    return result


# Изменение статуса записи
@router.put(
    "/appointments/{appointment_id}",
    response_model=AppointmentResponse
)
def update_appointment_status(
    appointment_id: int,
    appointment_data: AppointmentUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    allowed_statuses = [
        "pending",
        "confirmed",
        "completed",
        "cancelled"
    ]

    if appointment_data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Недопустимый статус записи"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Запись не найдена"
        )

    appointment.status = appointment_data.status

    db.commit()
    db.refresh(appointment)

    return appointment

# Удаление записи
@router.delete("/appointments/{appointment_id}")
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Запись не найдена"
        )

    db.delete(appointment)
    db.commit()

    return {
        "message": "Запись успешно удалена"
    }