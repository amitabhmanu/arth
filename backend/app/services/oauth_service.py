from authlib.integrations.httpx_client import AsyncOAuth2Client
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.user_repo import UserRepository
from app.utils.security import create_access_token
from app.models.user import User
from app.config import settings
from typing import Optional, Tuple
import httpx


class OAuthService:
    def __init__(self, session: AsyncSession):
        self.user_repo = UserRepository(session)
    
    async def authenticate_google(
        self,
        code: str,
        redirect_uri: str
    ) -> Optional[Tuple[User, str]]:
        """Authenticate user via Google OAuth"""
        if not settings.google_client_id or not settings.google_client_secret:
            raise ValueError("Google OAuth not configured")
        
        # Exchange code for token
        client = AsyncOAuth2Client(
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
            redirect_uri=redirect_uri
        )
        
        try:
            token = await client.fetch_token(
                'https://accounts.google.com/o/oauth2/token',
                code=code
            )
            
            # Get user info from Google
            async with httpx.AsyncClient() as http_client:
                response = await http_client.get(
                    'https://www.googleapis.com/oauth2/v2/userinfo',
                    headers={'Authorization': f'Bearer {token["access_token"]}'}
                )
                response.raise_for_status()
                google_user = response.json()
            
            # Find or create user
            user = await self._find_or_create_oauth_user(
                provider='google',
                provider_id=google_user['id'],
                email=google_user['email'],
                username=google_user.get('name', google_user['email'].split('@')[0])
            )
            
            # Create JWT token
            access_token = create_access_token(
                data={"sub": str(user.id), "username": user.username}
            )
            
            return user, access_token
        except Exception as e:
            raise ValueError(f"Google OAuth authentication failed: {str(e)}")
    
    async def authenticate_microsoft(
        self,
        code: str,
        redirect_uri: str
    ) -> Optional[Tuple[User, str]]:
        """Authenticate user via Microsoft OAuth"""
        if not settings.microsoft_client_id or not settings.microsoft_client_secret:
            raise ValueError("Microsoft OAuth not configured")
        
        # Exchange code for token
        client = AsyncOAuth2Client(
            client_id=settings.microsoft_client_id,
            client_secret=settings.microsoft_client_secret,
            redirect_uri=redirect_uri
        )
        
        try:
            token = await client.fetch_token(
                'https://login.microsoftonline.com/common/oauth2/v2.0/token',
                code=code
            )
            
            # Get user info from Microsoft
            async with httpx.AsyncClient() as http_client:
                response = await http_client.get(
                    'https://graph.microsoft.com/v1.0/me',
                    headers={'Authorization': f'Bearer {token["access_token"]}'}
                )
                response.raise_for_status()
                ms_user = response.json()
            
            # Extract email (can be mail or userPrincipalName)
            email = ms_user.get('mail') or ms_user.get('userPrincipalName')
            if not email:
                raise ValueError("Microsoft account does not have an email address")
            
            # Find or create user
            user = await self._find_or_create_oauth_user(
                provider='microsoft',
                provider_id=ms_user['id'],
                email=email,
                username=ms_user.get('displayName', email.split('@')[0])
            )
            
            # Create JWT token
            access_token = create_access_token(
                data={"sub": str(user.id), "username": user.username}
            )
            
            return user, access_token
        except Exception as e:
            raise ValueError(f"Microsoft OAuth authentication failed: {str(e)}")
    
    async def _find_or_create_oauth_user(
        self,
        provider: str,
        provider_id: str,
        email: str,
        username: str
    ) -> User:
        """Find existing OAuth user or create new one, auto-linking by email"""
        # Check if OAuth account already exists
        existing_oauth = await self.user_repo.get_by_oauth(provider, provider_id)
        if existing_oauth:
            return existing_oauth
        
        # Check if email already exists (auto-link to existing account)
        existing_email = await self.user_repo.get_by_email(email)
        if existing_email:
            # Link OAuth to existing account
            return await self.user_repo.link_oauth_account(
                user_id=existing_email.id,
                provider=provider,
                oauth_id=provider_id,
                oauth_email=email
            )
        
        # Ensure username is unique
        base_username = username
        counter = 1
        while await self.user_repo.get_by_username(username):
            username = f"{base_username}_{counter}"
            counter += 1
        
        # Create new user with OAuth data
        user = await self.user_repo.create(
            username=username,
            email=email,
            password_hash=None,  # OAuth users don't have passwords
            oauth_provider=provider,
            oauth_id=provider_id,
            oauth_email=email
        )
        return user

