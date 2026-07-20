"""Risk management models."""

from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Risk(Base):
    """Risk model."""

    __tablename__ = "risks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    risk_category = Column(String(100), nullable=False)  # technical, operational, compliance, etc.
    likelihood = Column(Integer, default=1)  # 1-5 scale
    impact = Column(Integer, default=1)  # 1-5 scale
    calculated_score = Column(Integer, nullable=True)  # likelihood * impact
    status = Column(String(50), default="identified")  # identified, mitigating, mitigated, accepted
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="risks")
    assessments = relationship("RiskAssessment", back_populates="risk", cascade="all, delete-orphan")
    mitigations = relationship("Mitigation", back_populates="risk", cascade="all, delete-orphan")
    assets = relationship("Asset", secondary="asset_risks", back_populates="risks")

    class Config:
        """Pydantic config."""
        from_attributes = True


class RiskAssessment(Base):
    """Risk Assessment model."""

    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    risk_id = Column(Integer, ForeignKey("risks.id", ondelete="CASCADE"), nullable=False)
    assessment_date = Column(DateTime, default=datetime.utcnow)
    likelihood = Column(Integer, nullable=False)  # 1-5
    impact = Column(Integer, nullable=False)  # 1-5
    mitigation_strategy = Column(Text, nullable=True)
    assessed_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    risk = relationship("Risk", back_populates="assessments")

    class Config:
        """Pydantic config."""
        from_attributes = True


class Mitigation(Base):
    """Risk Mitigation model."""

    __tablename__ = "mitigations"

    id = Column(Integer, primary_key=True, index=True)
    risk_id = Column(Integer, ForeignKey("risks.id", ondelete="CASCADE"), nullable=False)
    strategy = Column(Text, nullable=False)
    responsible_party = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    due_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="open")  # open, in_progress, completed
    progress = Column(Integer, default=0)  # 0-100%
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    risk = relationship("Risk", back_populates="mitigations")

    class Config:
        """Pydantic config."""
        from_attributes = True
