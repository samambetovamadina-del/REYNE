
from sqlalchemy import Column, Integer, String, Text, Float, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)

    price = Column(Float, nullable=False)

    duration = Column(Integer, nullable=False)

    image = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True)

    appointments = relationship(
        "Appointment",
        back_populates="service"
    )
