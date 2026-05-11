from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.config import settings
from app.services.auth import AuthService
from app.schemas.auth import Token, UserCreate, UserResponse, LoginRequest, RefreshTokenRequest
from app.core.dependencies import get_current_active_user

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


@router.post("/login", response_model=Token)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Login endpoint."""
    auth_service = AuthService(db)
    user = await auth_service.authenticate_user(request.email, request.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth_service.create_access_token(
        data={"sub": str(user.id), "role": user.role}
    )
    refresh_token = auth_service.create_refresh_token(
        data={"sub": str(user.id), "role": user.role}
    )

    # Update last login
    await auth_service.update_last_login(user.id)

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Refresh access token."""
    auth_service = AuthService(db)
    access_token = await auth_service.refresh_access_token(request.refresh_token)

    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Generate new refresh token as well
    # Extract user info from the new access token for refresh token
    token_data = auth_service.verify_token(access_token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token validation failed"
        )

    refresh_token = auth_service.create_refresh_token(
        data={"sub": str(token_data.user_id), "role": token_data.role}
    )

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Register new user (admin only in production)."""
    auth_service = AuthService(db)

    try:
        user = await auth_service.create_user(user_data)
        return UserResponse.model_validate(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=UserResponse)
async def read_users_me(
    current_user = Depends(get_current_active_user)
) -> Any:
    """Get current user information."""
    return UserResponse.model_validate(current_user)


@router.post("/logout")
async def logout(
    current_user = Depends(get_current_active_user)
) -> Any:
    """Logout endpoint (client should discard tokens)."""
    return {"message": "Successfully logged out"}