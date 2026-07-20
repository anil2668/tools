"""Compliance models."""

from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class ComplianceFramework(Base):
    """Compliance Framework model."""

    __tablename__ = "compliance_frameworks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)  # ISO27001, NIST CSF, CIS
    version = Column(String(20), nullable=True)
    requirements_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    requirements = relationship("ComplianceRequirement", back_populates="framework", cascade="all, delete-orphan")
    gaps = relationship("ComplianceGap", back_populates="framework", cascade="all, delete-orphan")

    class Config:
        """Pydantic config."""
        from_attributes = True


class ComplianceRequirement(Base):
    """Compliance Requirement model."""

    __tablename__ = "compliance_requirements"

    id = Column(Integer, primary_key=True, index=True)
    framework_id = Column(Integer, ForeignKey("compliance_frameworks.id", ondelete="CASCADE"), nullable=False)
    requirement_id = Column(String(100), nullable=False)  # A.5.1, etc.
    description = Column(Text, nullable=False)
    controls_required = Column(String(500), nullable=True)  # JSON array
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    framework = relationship("ComplianceFramework", back_populates="requirements")

    class Config:
        """Pydantic config."""
        from_attributes = True


class ComplianceMapping(Base):
    """Compliance Mapping model (links policies to requirements)."""

    __tablename__ = "compliance_mappings"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete="CASCADE"), nullable=False)
    control_id = Column(Integer, ForeignKey("controls.id", ondelete="CASCADE"), nullable=False)
    requirement_id = Column(String(100), nullable=False)
    evidence = Column(Text, nullable=True)
    mapped_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    class Config:
        """Pydantic config."""
        from_attributes = True


class ComplianceGap(Base):
    """Compliance Gap model."""

    __tablename__ = "compliance_gaps"

    id = Column(Integer, primary_key=True, index=True)
    framework_id = Column(Integer, ForeignKey("compliance_frameworks.id", ondelete="CASCADE"), nullable=False)
    requirement_id = Column(String(100), nullable=False)
    gap_description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False)  # high, medium, low
    remediation_plan = Column(Text, nullable=True)
    target_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="open")  # open, in_progress, resolved
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    framework = relationship("ComplianceFramework", back_populates="gaps")

    class Config:
        """Pydantic config."""
        from_attributes = True
