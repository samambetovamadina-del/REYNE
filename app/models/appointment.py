
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    client_name = Column(String(100), nullable=False)

    phone = Column(String(20), nullable=False)

    service_id = Column(
        Integer,
        ForeignKey("services.id", ondelete="SET NULL"),
        nullable=True
    )

    service_name = Column(String(150), nullable=True)

    appointment_date = Column(DateTime, nullable=False)

    comment = Column(Text, nullable=True)

    status = Column(String(30), default="pending")

    created_at = Column(DateTime, server_default=func.now())

    user = relationship(
        "User",
        back_populates="appointments"
    )

    service = relationship(
        "Service",
        back_populates="appointments"
    )
