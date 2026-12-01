
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.service import Service
from app.schemas.service import (
    ServiceCreate,
    ServiceResponse,
    ServiceUpdate
)
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/services",
    tags=["Services"]
)


# Получение всех активных услуг
@router.get("/", response_model=list[ServiceResponse])
def get_services(db: Session = Depends(get_db)):

    return db.query(Service).filter(
        Service.is_active == True
    ).all()


# Получение одной услуги
@router.get("/{service_id}", response_model=ServiceResponse)
def get_service(service_id: int, db: Session = Depends(get_db)):

    service = db.query(Service).filter(
        Service.id == service_id,
        Service.is_active == True
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена"
        )

    return service


# Добавление услуги (только администратор)
@router.post("/", response_model=ServiceResponse)
def create_service(
    service_data: ServiceCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    new_service = Service(**service_data.model_dump())

    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return new_service


# Изменение услуги (только администратор)
@router.put("/{service_id}", response_model=ServiceResponse)
def update_service(
    service_id: int,
    service_data: ServiceUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):

    service = db.query(Service).filter(
        Service.id == service_id
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена"
        )

    update_data = service_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(service, key, value)

    db.commit()
    db.refresh(service)

    return service


# Полное удаление услуги
@router.delete("/{service_id}")
def delete_service(
    service_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    service = db.query(Service).filter(
        Service.id == service_id
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена"
        )

    # Сохраняем название услуги в старых записях
    for appointment in service.appointments:
        appointment.service_name = service.name
        appointment.service = None

    # Полностью удаляем услугу из базы
    db.delete(service)
    db.commit()

    return {
        "message": "Услуга полностью удалена"
    }