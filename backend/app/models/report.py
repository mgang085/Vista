from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)

    # Report details
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    report_type = Column(String, nullable=False)  # dashboard, inventory, firmware, etc.

    # Filters and configuration
    filters = Column(JSON, default={})
    configuration = Column(JSON, default={})

    # Output
    format = Column(String, nullable=False)  # csv, pdf
    file_path = Column(String, nullable=True)
    file_size = Column(Integer, nullable=True)

    # Status
    status = Column(String, default="pending")  # pending, generating, completed, failed

    # Error information
    error_message = Column(Text, nullable=True)

    # Created by
    created_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    created_by_user = relationship("User", back_populates="reports")


class ReportSchedule(Base):
    __tablename__ = "report_schedules"

    id = Column(Integer, primary_key=True, index=True)

    # Schedule details
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    report_type = Column(String, nullable=False)

    # Filters and configuration
    filters = Column(JSON, default={})
    configuration = Column(JSON, default={})

    # Schedule configuration
    schedule_type = Column(String, nullable=False)  # daily, weekly, monthly
    schedule_config = Column(JSON, default={})  # Cron-like configuration

    # Output format
    format = Column(String, nullable=False)  # csv, pdf

    # Email configuration
    email_enabled = Column(Boolean, default=False)
    email_recipients = Column(JSON, default=[])

    # Status
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime(timezone=True), nullable=True)
    next_run = Column(DateTime(timezone=True), nullable=True)

    # Created by
    created_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    created_by_user = relationship("User", back_populates="report_schedules")
