"""Risk management router."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.risk import Risk, RiskAssessment, Mitigation
from app.models.user import User
from app.schemas import risk as risk_schemas
from app.services import auth_service, risk_service

router = APIRouter()


@router.post("/register", response_model=risk_schemas.RiskResponse)
async def create_risk(
    risk_data: risk_schemas.RiskCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new risk."""
    new_risk = Risk(
        title=risk_data.title,
        description=risk_data.description,
        risk_category=risk_data.risk_category,
        likelihood=risk_data.likelihood,
        impact=risk_data.impact,
        calculated_score=risk_data.likelihood * risk_data.impact,
        owner_id=current_user.id
    )
    db.add(new_risk)
    db.commit()
    db.refresh(new_risk)
    return new_risk


@router.get("/register", response_model=List[risk_schemas.RiskResponse])
async def list_risks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all risks."""
    return db.query(Risk).offset(skip).limit(limit).all()


@router.get("/register/{risk_id}", response_model=risk_schemas.RiskResponse)
async def get_risk(risk_id: int, db: Session = Depends(get_db)):
    """Get risk by ID."""
    risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    return risk


@router.put("/register/{risk_id}", response_model=risk_schemas.RiskResponse)
async def update_risk(
    risk_id: int,
    risk_data: risk_schemas.RiskUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Update a risk."""
    risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    for key, value in risk_data.dict(exclude_unset=True).items():
        if key in ["likelihood", "impact"]:
            setattr(risk, key, value)
        else:
            setattr(risk, key, value)
    
    # Recalculate score
    risk.calculated_score = risk.likelihood * risk.impact
    
    db.commit()
    db.refresh(risk)
    return risk


@router.post("/assessments", response_model=risk_schemas.RiskAssessmentResponse)
async def create_assessment(
    assessment_data: risk_schemas.RiskAssessmentCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a risk assessment."""
    new_assessment = RiskAssessment(
        risk_id=assessment_data.risk_id,
        likelihood=assessment_data.likelihood,
        impact=assessment_data.impact,
        mitigation_strategy=assessment_data.mitigation_strategy,
        assessed_by=current_user.id,
        notes=assessment_data.notes
    )
    db.add(new_assessment)
    db.commit()
    db.refresh(new_assessment)
    return new_assessment


@router.get("/assessments", response_model=List[risk_schemas.RiskAssessmentResponse])
async def list_assessments(risk_id: int = None, db: Session = Depends(get_db)):
    """List risk assessments."""
    query = db.query(RiskAssessment)
    if risk_id:
        query = query.filter(RiskAssessment.risk_id == risk_id)
    return query.all()


@router.get("/score/{risk_id}", response_model=dict)
async def get_risk_score(risk_id: int, db: Session = Depends(get_db)):
    """Get calculated risk score."""
    risk = db.query(Risk).filter(Risk.id == risk_id).first()
    if not risk:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    return {
        "risk_id": risk.id,
        "likelihood": risk.likelihood,
        "impact": risk.impact,
        "calculated_score": risk.calculated_score,
        "score_level": risk_service.get_risk_level(risk.calculated_score)
    }


@router.post("/mitigations", response_model=risk_schemas.MitigationResponse)
async def create_mitigation(
    mitigation_data: risk_schemas.MitigationCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a risk mitigation."""
    new_mitigation = Mitigation(
        risk_id=mitigation_data.risk_id,
        strategy=mitigation_data.strategy,
        responsible_party=current_user.id,
        due_date=mitigation_data.due_date
    )
    db.add(new_mitigation)
    db.commit()
    db.refresh(new_mitigation)
    return new_mitigation
