from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    logo_url = Column(String, nullable=True)

    # Settings
    settings = Column(JSON, default={})  # Custom settings per organization

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

    # Relationships
    users = relationship("User", back_populates="organization")
    sites = relationship("Site", back_populates="organization", cascade="all, delete-orphan")
    aruba_customers = relationship("ArubaCustomer", back_populates="organization")


class Site(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    location = Column(String, nullable=True)
    description = Column(String, nullable=True)

    # Aruba Central specific
    aruba_site_id = Column(String, nullable=True, index=True)
    aruba_customer_id = Column(String, nullable=True)

    # Organization
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"))

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

    # Site-specific settings
    settings = Column(JSON, default={})

    # Relationships
    organization = relationship("Organization", back_populates="sites")
    users = relationship("User", secondary="user_sites", back_populates="accessible_sites")
    devices = relationship("Device", back_populates="site")
    conference_schedules = relationship("ConferenceSchedule", back_populates="site")
