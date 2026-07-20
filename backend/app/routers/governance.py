"""Governance router."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.governance import Policy, Standard, Control
from app.models.user import User
from app.schemas import governance as governance_schemas
from app.services import auth_service

router = APIRouter()


@router.post("/policies", response_model=governance_schemas.PolicyResponse)
async def create_policy(
    policy_data: governance_schemas.PolicyCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new policy."""
    new_policy = Policy(
        name=policy_data.name,
        description=policy_data.description,
        policy_type=policy_data.policy_type,
        status=policy_data.status or "draft",
        created_by=current_user.id
    )
    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)
    return new_policy


@router.get("/policies", response_model=List[governance_schemas.PolicyResponse])
async def list_policies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all policies."""
    return db.query(Policy).offset(skip).limit(limit).all()


@router.get("/policies/{policy_id}", response_model=governance_schemas.PolicyResponse)
async def get_policy(policy_id: int, db: Session = Depends(get_db)):
    """Get policy by ID."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.put("/policies/{policy_id}", response_model=governance_schemas.PolicyResponse)
async def update_policy(
    policy_id: int,
    policy_data: governance_schemas.PolicyUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Update a policy."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    for key, value in policy_data.dict(exclude_unset=True).items():
        setattr(policy, key, value)
    
    db.commit()
    db.refresh(policy)
    return policy


@router.delete("/policies/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy(
    policy_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a policy."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    db.delete(policy)
    db.commit()


@router.post("/standards", response_model=governance_schemas.StandardResponse)
async def create_standard(
    standard_data: governance_schemas.StandardCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new standard/framework."""
    new_standard = Standard(
        name=standard_data.name,
        description=standard_data.description,
        framework=standard_data.framework,
        version=standard_data.version
    )
    db.add(new_standard)
    db.commit()
    db.refresh(new_standard)
    return new_standard


@router.get("/standards", response_model=List[governance_schemas.StandardResponse])
async def list_standards(db: Session = Depends(get_db)):
    """List all standards/frameworks."""
    return db.query(Standard).all()


@router.post("/controls", response_model=governance_schemas.ControlResponse)
async def create_control(
    control_data: governance_schemas.ControlCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new control."""
    new_control = Control(
        name=control_data.name,
        description=control_data.description,
        control_type=control_data.control_type,
        policy_id=control_data.policy_id,
        owner_id=current_user.id
    )
    db.add(new_control)
    db.commit()
    db.refresh(new_control)
    return new_control


@router.get("/controls", response_model=List[governance_schemas.ControlResponse])
async def list_controls(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all controls."""
    return db.query(Control).offset(skip).limit(limit).all()
