from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.user_repo import UserRepository
from app.utils.security import verify_password, get_password_hash, create_access_token
from app.models.user import User
from typing import Optional, Tuple
from datetime import timedelta


class AuthService:
    def __init__(self, session: AsyncSession):
        self.user_repo = UserRepository(session)
    
    async def register_user(
        self,
        username: str,
        email: str,
        password: str
    ) -> Tuple[User, str]:
        """Register a new user and return user with access token"""
        # Check if user already exists
        existing_user = await self.user_repo.get_by_username_or_email(username)
        if existing_user:
            raise ValueError("Username or email already exists")
        
        existing_email = await self.user_repo.get_by_email(email)
        if existing_email:
            raise ValueError("Email already exists")
        
        # Hash password
        password_hash = get_password_hash(password)
        
        # Create user
        user = await self.user_repo.create(
            username=username,
            email=email,
            password_hash=password_hash
        )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )
        
        return user, access_token
    
    async def authenticate_user(
        self,
        username_or_email: str,
        password: str
    ) -> Optional[Tuple[User, str]]:
        """Authenticate user and return user with access token"""
        # Get user by username or email
        user = await self.user_repo.get_by_username_or_email(username_or_email)
        if not user:
            return None
        
        # Verify password (skip if user has no password - OAuth user)
        if user.password_hash is None:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )
        
        return user, access_token
    
    async def get_current_user(self, user_id: str) -> Optional[User]:
        """Get current user by ID"""
        from uuid import UUID
        try:
            uuid_obj = UUID(user_id)
            return await self.user_repo.get_by_id(uuid_obj)
        except ValueError:
            return None

