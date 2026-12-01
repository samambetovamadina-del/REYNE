
from datetime import datetime, date, timedelta, time as datetime_time

from fastapi import APIRouter, Depends, HTTPException, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path

from app.database import get_db
from app.models.appointment import Appointment
from app.models.service import Service
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentResponse
)

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"]
)

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

# Рабочее время REYNE
OPENING_TIME = datetime_time(10, 0)
CLOSING_TIME = datetime_time(20, 0)


# Общая проверка времени записи
def check_appointment_time(
    db: Session,
    appointment_date: datetime,
    service: Service
):

    if appointment_date <= datetime.now():
        return "Нельзя записаться на прошедшую дату"

    opening_datetime = datetime.combine(
        appointment_date.date(),
        OPENING_TIME
    )

    closing_datetime = datetime.combine(
        appointment_date.date(),
        CLOSING_TIME
    )

    new_end = appointment_date + timedelta(
        minutes=service.duration
    )

    if (
        appointment_date < opening_datetime
        or new_end > closing_datetime
    ):
        return "Салон работает с 10:00 до 20:00. Выберите другое время."

    existing_appointments = db.query(
        Appointment,
        Service.duration
    ).join(
        Service,
        Appointment.service_id == Service.id
    ).filter(
        Appointment.status.in_(["pending", "confirmed"])
    ).all()

    for existing, existing_duration in existing_appointments:

        existing_end = existing.appointment_date + timedelta(
            minutes=existing_duration
        )

        if (
            appointment_date < existing_end
            and new_end > existing.appointment_date
        ):
            return "Это время уже занято. Выберите другое."

    return None


# Страница онлайн-записи
@router.get("/form")
def appointment_page(
    request: Request,
    db: Session = Depends(get_db)
):

    services_list = db.query(Service).filter(
        Service.is_active.is_(True)
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="appointment.html",
        context={
            "services": services_list,
            "error": None,
            "today": date.today().isoformat()
        }
    )


# Создание записи через HTML-форму
@router.post("/form")
def create_appointment_form(
    request: Request,
    client_name: str = Form(...),
    phone: str = Form(...),
    service_id: int = Form(...),
    appointment_day: str = Form(...),
    time: str = Form(...),
    comment: str = Form(""),
    db: Session = Depends(get_db)
):

    services_list = db.query(Service).filter(
        Service.is_active.is_(True)
    ).all()

    try:
        appointment_date = datetime.strptime(
            f"{appointment_day} {time}",
            "%Y-%m-%d %H:%M"
        )

    except ValueError:

        return templates.TemplateResponse(
            request=request,
            name="appointment.html",
            context={
                "services": services_list,
                "error": "Проверьте правильность даты и времени",
                "today": date.today().isoformat()
            },
            status_code=400
        )

    service = db.query(Service).filter(
        Service.id == service_id,
        Service.is_active.is_(True)
    ).first()

    error = None

    if not client_name.strip():
        error = "Введите ваше имя"

    elif not phone.strip():
        error = "Введите номер телефона"

    elif not service:
        error = "Выбранная услуга недоступна"

    else:
        error = check_appointment_time(
            db,
            appointment_date,
            service
        )

    if error:

        return templates.TemplateResponse(
            request=request,
            name="appointment.html",
            context={
                "services": services_list,
                "error": error,
                "today": date.today().isoformat()
            },
            status_code=400
        )

    new_appointment = Appointment(
        user_id=None,
        client_name=client_name.strip(),
        phone=phone.strip(),
        service_id=service_id,
        appointment_date=appointment_date,
        comment=comment.strip() or None
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return RedirectResponse(
        url="/appointments/success",
        status_code=303
    )


# Страница успешной записи
@router.get("/success")
def appointment_success(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="appointment_success.html",
        context={}
    )


# Создание записи через API
@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db)
):

    service = db.query(Service).filter(
        Service.id == appointment_data.service_id,
        Service.is_active.is_(True)
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена или недоступна"
        )

    error = check_appointment_time(
        db,
        appointment_data.appointment_date,
        service
    )

    if error:
        raise HTTPException(
            status_code=400,
            detail=error
        )

    new_appointment = Appointment(
        user_id=None,
        client_name=appointment_data.client_name,
        phone=appointment_data.phone,
        service_id=appointment_data.service_id,
        appointment_date=appointment_data.appointment_date,
        comment=appointment_data.comment
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment
