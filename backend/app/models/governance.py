"""Governance models (Policies, Standards, Controls)."""

from datetime import datetime
from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Policy(Base):
    """Policy model."""

    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    policy_type = Column(String(100), nullable=False)  # security, data, access, etc.
    status = Column(String(50), default="draft")  # draft, active, archived
    effective_date = Column(DateTime, nullable=True)
    version = Column(String(20), default="1.0")
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by_user = relationship("User", back_populates="policies")
    controls = relationship("Control", back_populates="policy")

    class Config:
        """Pydantic config."""
        from_attributes = True


class Standard(Base):
    """Standard/Framework model (ISO27001, NIST, CIS)."""

    __tablename__ = "standards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)  # ISO 27001, NIST CSF, etc.
    description = Column(Text, nullable=True)
    framework = Column(String(100), nullable=False)  # ISO27001, NIST_CSF, CIS_CONTROLS
    version = Column(String(20), nullable=True)
    metadata = Column(String(1000), nullable=True)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    requirements = relationship("ComplianceRequirement", back_populates="standard")

    class Config:
        """Pydantic config."""
        from_attributes = True


class Control(Base):
    """Control model."""

    __tablename__ = "controls"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    control_type = Column(String(50), nullable=False)  # preventive, detective, corrective
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete="CASCADE"), nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    implementation_status = Column(String(50), default="not_started")  # not_started, in_progress, implemented
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    policy = relationship("Policy", back_populates="controls")
    owner = relationship("User")

    class Config:
        """Pydantic config."""
        from_attributes = True
