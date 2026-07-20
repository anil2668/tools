"""Dashboard router."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.risk import Risk
from app.models.compliance import ComplianceGap
from app.models.audit import Audit, Finding
from app.services import auth_service, dashboard_service

router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary(
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard summary."""
    risks = db.query(Risk).all()
    gaps = db.query(ComplianceGap).all()
    audits = db.query(Audit).all()
    findings = db.query(Finding).all()
    
    return {
        "total_risks": len(risks),
        "high_risks": len([r for r in risks if r.calculated_score >= 15]),
        "total_gaps": len(gaps),
        "critical_gaps": len([g for g in gaps if g.severity == "critical"]),
        "total_audits": len(audits),
        "ongoing_audits": len([a for a in audits if a.status == "in_progress"]),
        "total_findings": len(findings),
        "open_findings": len([f for f in findings if f.status == "open"]),
        "compliance_score": 100 - (len([g for g in gaps if g.severity == "high"]) * 5)
    }


@router.get("/risk-metrics")
async def get_risk_metrics(
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get risk metrics."""
    risks = db.query(Risk).all()
    
    return {
        "by_category": dashboard_service.get_risks_by_category(risks),
        "by_status": dashboard_service.get_risks_by_status(risks),
        "by_score": dashboard_service.get_risks_by_score(risks)
    }


@router.get("/compliance-metrics")
async def get_compliance_metrics(
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get compliance metrics."""
    gaps = db.query(ComplianceGap).all()
    
    return {
        "by_framework": dashboard_service.get_gaps_by_framework(gaps),
        "by_severity": dashboard_service.get_gaps_by_severity(gaps),
        "remediation_status": dashboard_service.get_remediation_status(gaps)
    }


@router.get("/audit-metrics")
async def get_audit_metrics(
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get audit metrics."""
    audits = db.query(Audit).all()
    findings = db.query(Finding).all()
    
    return {
        "audits_by_status": dashboard_service.get_audits_by_status(audits),
        "findings_by_severity": dashboard_service.get_findings_by_severity(findings),
        "findings_by_audit": dashboard_service.get_findings_by_audit(findings)
    }
