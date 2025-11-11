from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.services.auth_service import AuthService
from app.services.oauth_service import OAuthService
from app.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    username: str  # Can be username or email
    password: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    created_at: str
    
    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user"""
    auth_service = AuthService(db)
    
    try:
        user, access_token = await auth_service.register_user(
            username=request.username,
            email=request.email,
            password=request.password
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    return AuthResponse(
        access_token=access_token,
        user=UserResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            created_at=user.created_at.isoformat()
        )
    )


@router.post("/login", response_model=AuthResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Login user"""
    auth_service = AuthService(db)
    
    result = await auth_service.authenticate_user(
        username_or_email=request.username,
        password=request.password
    )
    
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user, access_token = result
    
    return AuthResponse(
        access_token=access_token,
        user=UserResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            created_at=user.created_at.isoformat()
        )
    )


@router.get("/oauth/google")
async def google_oauth_redirect():
    """Redirect to Google OAuth consent screen"""
    if not settings.google_client_id:
        # Redirect back to frontend with error message
        return RedirectResponse(
            url=f"{settings.frontend_url}/login?error=Google OAuth is not configured. Please use email/password authentication."
        )
    
    redirect_uri = f"{settings.frontend_url}/auth/callback/google"
    scope = "openid email profile"
    
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.google_client_id}"
        f"&redirect_uri={redirect_uri}"
        f"&response_type=code"
        f"&scope={scope}"
        f"&access_type=offline"
        f"&prompt=consent"
    )
    return RedirectResponse(url=auth_url)


@router.get("/oauth/google/callback")
async def google_oauth_callback(
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """Handle Google OAuth callback"""
    try:
        oauth_service = OAuthService(db)
        
        redirect_uri = f"{settings.frontend_url}/auth/callback/google"
        result = await oauth_service.authenticate_google(code, redirect_uri)
        
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OAuth authentication failed"
            )
        
        user, access_token = result
        
        # Redirect to frontend with token
        return RedirectResponse(
            url=f"{settings.frontend_url}/auth/callback?token={access_token}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/oauth/microsoft")
async def microsoft_oauth_redirect():
    """Redirect to Microsoft OAuth consent screen"""
    if not settings.microsoft_client_id:
        # Redirect back to frontend with error message
        return RedirectResponse(
            url=f"{settings.frontend_url}/login?error=Microsoft OAuth is not configured. Please use email/password authentication."
        )
    
    redirect_uri = f"{settings.frontend_url}/auth/callback/microsoft"
    scope = "openid email profile"
    
    auth_url = (
        f"https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
        f"?client_id={settings.microsoft_client_id}"
        f"&redirect_uri={redirect_uri}"
        f"&response_type=code"
        f"&scope={scope}"
        f"&response_mode=query"
    )
    return RedirectResponse(url=auth_url)


@router.get("/oauth/microsoft/callback")
async def microsoft_oauth_callback(
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """Handle Microsoft OAuth callback"""
    try:
        oauth_service = OAuthService(db)
        
        redirect_uri = f"{settings.frontend_url}/auth/callback/microsoft"
        result = await oauth_service.authenticate_microsoft(code, redirect_uri)
        
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OAuth authentication failed"
            )
        
        user, access_token = result
        
        # Redirect to frontend with token
        return RedirectResponse(
            url=f"{settings.frontend_url}/auth/callback?token={access_token}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

