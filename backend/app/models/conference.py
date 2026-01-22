from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class ConferenceSchedule(Base):
    __tablename__ = "conference_schedules"

    id = Column(Integer, primary_key=True, index=True)

    # Conference details
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)

    # SSID configuration
    ssid_name = Column(String, nullable=False)
    ssid_config = Column(JSON, nullable=False)  # SSID configuration details

    # Site and group
    site_id = Column(Integer, ForeignKey("sites.id", ondelete="CASCADE"))
    ap_group = Column(String, nullable=True)

    # Schedule
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)

    # Status
    status = Column(String, default="scheduled")  # scheduled, deployed, active, completed, cancelled
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    removed_at = Column(DateTime(timezone=True), nullable=True)

    # Auto-removal
    auto_remove = Column(Boolean, default=True)

    # Deployment details
    deployment_details = Column(JSON, default={})

    # Created by
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    site = relationship("Site", back_populates="conference_schedules")
