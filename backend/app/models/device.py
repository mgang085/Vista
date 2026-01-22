from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, JSON, Float, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)

    # Device identification
    serial_number = Column(String, unique=True, index=True, nullable=False)
    mac_address = Column(String, index=True, nullable=True)
    model = Column(String, nullable=False)
    device_type = Column(String, nullable=False)  # switch, ap, gateway, controller

    # Network information
    ip_address = Column(String, nullable=True)
    hostname = Column(String, nullable=True)

    # Firmware
    firmware_version = Column(String, nullable=True)

    # Health and status
    status = Column(String, default="unknown")  # up, down, warning, unknown
    health_score = Column(Float, nullable=True)
    uptime = Column(Integer, nullable=True)  # in seconds
    cpu_utilization = Column(Float, nullable=True)
    memory_utilization = Column(Float, nullable=True)

    # Site association
    site_id = Column(Integer, ForeignKey("sites.id", ondelete="CASCADE"))

    # Aruba Central specific
    aruba_device_id = Column(String, index=True, nullable=True)
    aruba_group = Column(String, nullable=True)

    # Client information (for APs)
    client_count = Column(Integer, default=0)

    # Additional details
    details = Column(JSON, default={})  # Store additional device-specific data

    # Metadata
    last_seen = Column(DateTime(timezone=True), nullable=True)
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    site = relationship("Site", back_populates="devices")
    inventory = relationship("DeviceInventory", back_populates="device", uselist=False)


class DeviceInventory(Base):
    __tablename__ = "device_inventory"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), unique=True)

    # Hardware details
    manufacturer = Column(String, nullable=True)
    part_number = Column(String, nullable=True)
    hardware_version = Column(String, nullable=True)

    # Warranty and support
    warranty_expiry = Column(DateTime(timezone=True), nullable=True)
    support_level = Column(String, nullable=True)

    # Configuration
    configuration = Column(Text, nullable=True)
    last_config_change = Column(DateTime(timezone=True), nullable=True)

    # Additional inventory data
    inventory_data = Column(JSON, default={})

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    device = relationship("Device", back_populates="inventory")
