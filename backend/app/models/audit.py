"""Audit management models."""

from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Audit(Base):
    """Audit model."""

    __tablename__ = "audits"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    audit_type = Column(String(50), nullable=False)  # internal, external, compliance
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="planned")  # planned, in_progress, completed
    description = Column(Text, nullable=True)
    audit_lead_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    audit_lead = relationship("User", back_populates="audits")
    findings = relationship("Finding", back_populates="audit", cascade="all, delete-orphan")

    class Config:
        """Pydantic config."""
        from_attributes = True


class Finding(Base):
    """Audit Finding model."""

    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audits.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False)  # critical, high, medium, low
    finding_date = Column(DateTime, default=datetime.utcnow)
    evidence = Column(Text, nullable=True)
    identified_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(50), default="open")  # open, in_progress, resolved
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    audit = relationship("Audit", back_populates="findings")
    corrective_actions = relationship("CorrectiveAction", back_populates="finding", cascade="all, delete-orphan")

    class Config:
        """Pydantic config."""
        from_attributes = True


class CorrectiveAction(Base):
    """Corrective Action model."""

    __tablename__ = "corrective_actions"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id", ondelete="CASCADE"), nullable=False)
    action_description = Column(Text, nullable=False)
    responsible_party = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    due_date = Column(DateTime, nullable=False)
    status = Column(String(50), default="open")  # open, in_progress, completed, verified
    completion_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    finding = relationship("Finding", back_populates="corrective_actions")

    class Config:
        """Pydantic config."""
        from_attributes = True
