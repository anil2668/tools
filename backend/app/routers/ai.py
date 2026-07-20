"""AI services router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas import ai as ai_schemas
from app.services import auth_service, ai_service

router = APIRouter()


@router.post("/risk-analysis", response_model=dict)
async def analyze_risk(
    request: ai_schemas.RiskAnalysisRequest,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-assisted risk analysis."""
    try:
        analysis = await ai_service.analyze_risk(request.risk_description)
        return {
            "success": True,
            "analysis": analysis,
            "mitigation_suggestions": await ai_service.suggest_mitigations(request.risk_description)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compliance-recommendations", response_model=dict)
async def get_compliance_recommendations(
    request: ai_schemas.ComplianceRecommendationRequest,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-assisted compliance recommendations."""
    try:
        recommendations = await ai_service.get_compliance_recommendations(
            request.framework,
            request.current_status
        )
        return {
            "success": True,
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/policy-generation", response_model=dict)
async def generate_policy(
    request: ai_schemas.PolicyGenerationRequest,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Generate policy using AI."""
    try:
        policy = await ai_service.generate_policy(
            request.policy_type,
            request.framework
        )
        return {
            "success": True,
            "policy": policy
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
