"""Asset management router."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.asset import Asset
from app.models.user import User
from app.schemas import asset as asset_schemas
from app.services import auth_service

router = APIRouter()


@router.post("/inventory", response_model=asset_schemas.AssetResponse)
async def create_asset(
    asset_data: asset_schemas.AssetCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new asset."""
    new_asset = Asset(
        name=asset_data.name,
        asset_type=asset_data.asset_type,
        description=asset_data.description,
        criticality=asset_data.criticality,
        location=asset_data.location,
        owner_id=current_user.id
    )
    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)
    return new_asset


@router.get("/inventory", response_model=List[asset_schemas.AssetResponse])
async def list_assets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all assets."""
    return db.query(Asset).offset(skip).limit(limit).all()


@router.get("/inventory/{asset_id}", response_model=asset_schemas.AssetResponse)
async def get_asset(asset_id: int, db: Session = Depends(get_db)):
    """Get asset by ID."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset


@router.put("/inventory/{asset_id}", response_model=asset_schemas.AssetResponse)
async def update_asset(
    asset_id: int,
    asset_data: asset_schemas.AssetUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Update an asset."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    for key, value in asset_data.dict(exclude_unset=True).items():
        setattr(asset, key, value)
    
    db.commit()
    db.refresh(asset)
    return asset


@router.delete("/inventory/{asset_id}", status_code=204)
async def delete_asset(
    asset_id: int,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an asset."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    db.delete(asset)
    db.commit()
