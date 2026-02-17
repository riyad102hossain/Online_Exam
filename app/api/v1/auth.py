"""
Authentication endpoints
"""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import Token, LoginRequest
from app.schemas.user import UserCreate, UserResponse
from app.crud.user import user_crud
from app.core.security import create_access_token, create_refresh_token
from app.core.dependencies import CurrentUser
from app.core.exceptions import BadRequestException, UnauthorizedException


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Register a new student user (admin registration is disabled)
    """
    # Check if user already exists
    existing_user = await user_crud.get_by_email(db, email=user_in.email)
    if existing_user:
        raise BadRequestException(detail="Email already registered")
    
    # Force role to student (admin can only be created via seed script)
    user_data = user_in.model_dump()
    user_data["role"] = "student"
    
    # Create user
    user = await user_crud.create(db, obj_in=user_data)
    
    return user


@router.post("/login", response_model=Token)
async def login(
    credentials: LoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Login and get JWT tokens
    """
    # Authenticate user
    user = await user_crud.authenticate(
        db,
        email=credentials.email,
        password=credentials.password
    )
    
    if not user:
        raise UnauthorizedException(detail="Incorrect email or password")
    
    if not user.is_active:
        raise UnauthorizedException(detail="User account is inactive")
    
    # Create tokens
    access_token = create_access_token(subject=str(user.id))
    refresh_token = create_refresh_token(subject=str(user.id))
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: CurrentUser
):
    """
    Get current authenticated user information
    """
    return current_user

