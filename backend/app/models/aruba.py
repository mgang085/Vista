from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class ArubaCustomer(Base):
    __tablename__ = "aruba_customers"

    id = Column(Integer, primary_key=True, index=True)

    # Customer identification
    customer_id = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)

    # Organization association
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"))

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

    # Relationships
    organization = relationship("Organization", back_populates="aruba_customers")
    tokens = relationship("ArubaToken", back_populates="customer", cascade="all, delete-orphan")


class ArubaToken(Base):
    __tablename__ = "aruba_tokens"

    id = Column(Integer, primary_key=True, index=True)

    # Customer association
    customer_id = Column(Integer, ForeignKey("aruba_customers.id", ondelete="CASCADE"))

    # Token information
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=True)
    token_type = Column(String, default="Bearer")

    # Expiration
    expires_at = Column(DateTime(timezone=True), nullable=False)
    refresh_expires_at = Column(DateTime(timezone=True), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    customer = relationship("ArubaCustomer", back_populates="tokens")

    @property
    def is_expired(self) -> bool:
        """Check if token is expired."""
        from datetime import datetime
        return datetime.utcnow() > self.expires_at

    @property
    def time_until_expiry(self) -> int:
        """Get time until expiry in seconds."""
        from datetime import datetime
        delta = self.expires_at - datetime.utcnow()
        return max(0, int(delta.total_seconds()))
