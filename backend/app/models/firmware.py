from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class FirmwareCompliance(Base):
    __tablename__ = "firmware_compliance"

    id = Column(Integer, primary_key=True, index=True)

    # Device type
    device_type = Column(String, nullable=False, index=True)  # switch, ap, gateway, controller

    # Target firmware version
    target_version = Column(String, nullable=False)
    minimum_version = Column(String, nullable=False)

    # Compliance settings
    allow_minor_updates = Column(Boolean, default=True)

    # Description
    description = Column(String, nullable=True)

    # Available versions (cached from Aruba Central)
    available_versions = Column(JSON, default=[])

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
