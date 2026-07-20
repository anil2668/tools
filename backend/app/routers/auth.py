"""Authentication router."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, Role
from app.schemas import auth as auth_schemas
from app.services import auth_service

router = APIRouter()


@router.post("/register", response_model=auth_schemas.UserResponse)
async def register(user_data: auth_schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    new_user = auth_service.create_user(user_data, db)
    return new_user


@router.post("/login", response_model=auth_schemas.TokenResponse)
async def login(credentials: auth_schemas.LoginRequest, db: Session = Depends(get_db)):
    """User login."""
    user = auth_service.authenticate_user(credentials.email, credentials.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    token = auth_service.create_access_token(user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email
    }


@router.post("/refresh", response_model=auth_schemas.TokenResponse)
async def refresh_token(request: auth_schemas.RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token."""
    user_id = auth_service.verify_token(request.refresh_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    token = auth_service.create_access_token(user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email
    }


@router.get("/me", response_model=auth_schemas.UserResponse)
async def get_current_user(current_user: User = Depends(auth_service.get_current_user)):
    """Get current user information."""
    return current_user


@router.put("/me", response_model=auth_schemas.UserResponse)
async def update_user(
    user_update: auth_schemas.UserUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information."""
    if user_update.full_name:
        current_user.full_name = user_update.full_name
    
    db.commit()
    db.refresh(current_user)
    return current_user
