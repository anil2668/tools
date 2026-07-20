"""Compliance router."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.compliance import ComplianceFramework, ComplianceGap, ComplianceRequirement
from app.models.user import User
from app.schemas import compliance as compliance_schemas
from app.services import auth_service

router = APIRouter()


@router.get("/frameworks", response_model=List[compliance_schemas.ComplianceFrameworkResponse])
async def list_frameworks(db: Session = Depends(get_db)):
    """List all compliance frameworks."""
    return db.query(ComplianceFramework).all()


@router.post("/frameworks", response_model=compliance_schemas.ComplianceFrameworkResponse)
async def create_framework(
    framework_data: compliance_schemas.ComplianceFrameworkCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new compliance framework."""
    new_framework = ComplianceFramework(
        name=framework_data.name,
        version=framework_data.version
    )
    db.add(new_framework)
    db.commit()
    db.refresh(new_framework)
    return new_framework


@router.get("/status", response_model=dict)
async def get_compliance_status(db: Session = Depends(get_db)):
    """Get overall compliance status."""
    frameworks = db.query(ComplianceFramework).all()
    gaps = db.query(ComplianceGap).all()
    
    return {
        "total_frameworks": len(frameworks),
        "total_gaps": len(gaps),
        "high_severity_gaps": len([g for g in gaps if g.severity == "high"]),
        "compliance_score": 100 - (len([g for g in gaps if g.severity == "high"]) * 10)
    }


@router.get("/gaps", response_model=List[compliance_schemas.ComplianceGapResponse])
async def list_gaps(framework_id: int = None, db: Session = Depends(get_db)):
    """List compliance gaps."""
    query = db.query(ComplianceGap)
    if framework_id:
        query = query.filter(ComplianceGap.framework_id == framework_id)
    return query.all()


@router.post("/gaps", response_model=compliance_schemas.ComplianceGapResponse)
async def create_gap(
    gap_data: compliance_schemas.ComplianceGapCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a compliance gap."""
    new_gap = ComplianceGap(
        framework_id=gap_data.framework_id,
        requirement_id=gap_data.requirement_id,
        gap_description=gap_data.gap_description,
        severity=gap_data.severity,
        remediation_plan=gap_data.remediation_plan,
        target_date=gap_data.target_date
    )
    db.add(new_gap)
    db.commit()
    db.refresh(new_gap)
    return new_gap
