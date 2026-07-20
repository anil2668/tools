"""Audit management router."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.audit import Audit, Finding, CorrectiveAction
from app.models.user import User
from app.schemas import audit as audit_schemas
from app.services import auth_service

router = APIRouter()


@router.post("/", response_model=audit_schemas.AuditResponse)
async def create_audit(
    audit_data: audit_schemas.AuditCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new audit."""
    new_audit = Audit(
        title=audit_data.title,
        audit_type=audit_data.audit_type,
        start_date=audit_data.start_date,
        description=audit_data.description,
        audit_lead_id=current_user.id
    )
    db.add(new_audit)
    db.commit()
    db.refresh(new_audit)
    return new_audit


@router.get("/", response_model=List[audit_schemas.AuditResponse])
async def list_audits(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all audits."""
    return db.query(Audit).offset(skip).limit(limit).all()


@router.get("/{audit_id}", response_model=audit_schemas.AuditResponse)
async def get_audit(audit_id: int, db: Session = Depends(get_db)):
    """Get audit by ID."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit


@router.post("/{audit_id}/findings", response_model=audit_schemas.FindingResponse)
async def create_finding(
    audit_id: int,
    finding_data: audit_schemas.FindingCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Add a finding to an audit."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    new_finding = Finding(
        audit_id=audit_id,
        title=finding_data.title,
        description=finding_data.description,
        severity=finding_data.severity,
        evidence=finding_data.evidence,
        identified_by=current_user.id
    )
    db.add(new_finding)
    db.commit()
    db.refresh(new_finding)
    return new_finding


@router.get("/{audit_id}/findings", response_model=List[audit_schemas.FindingResponse])
async def list_findings(audit_id: int, db: Session = Depends(get_db)):
    """List findings for an audit."""
    return db.query(Finding).filter(Finding.audit_id == audit_id).all()


@router.post("/findings/{finding_id}/corrective-actions", response_model=audit_schemas.CorrectiveActionResponse)
async def create_corrective_action(
    finding_id: int,
    action_data: audit_schemas.CorrectiveActionCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Add a corrective action to a finding."""
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    
    new_action = CorrectiveAction(
        finding_id=finding_id,
        action_description=action_data.action_description,
        responsible_party=current_user.id,
        due_date=action_data.due_date
    )
    db.add(new_action)
    db.commit()
    db.refresh(new_action)
    return new_action
