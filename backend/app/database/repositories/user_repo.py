from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from typing import Optional
import uuid


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self, 
        username: str, 
        email: str, 
        password_hash: str | None = None,
        oauth_provider: str | None = None,
        oauth_id: str | None = None,
        oauth_email: str | None = None
    ) -> User:
        """Create a new user"""
        user = User(
            id=uuid.uuid4(),
            username=username,
            email=email,
            password_hash=password_hash,
            oauth_provider=oauth_provider,
            oauth_id=oauth_id,
            oauth_email=oauth_email
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
    
    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Get user by ID"""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        result = await self.session.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_by_username_or_email(self, username_or_email: str) -> Optional[User]:
        """Get user by username or email"""
        result = await self.session.execute(
            select(User).where(
                (User.username == username_or_email) | (User.email == username_or_email)
            )
        )
        return result.scalar_one_or_none()
    
    async def update(self, user: User) -> User:
        """Update user"""
        await self.session.commit()
        await self.session.refresh(user)
        return user
    
    async def delete(self, user: User) -> None:
        """Delete user"""
        await self.session.delete(user)
        await self.session.commit()
    
    async def get_by_oauth(self, provider: str, oauth_id: str) -> Optional[User]:
        """Get user by OAuth provider and OAuth ID"""
        result = await self.session.execute(
            select(User).where(
                (User.oauth_provider == provider) & (User.oauth_id == oauth_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def link_oauth_account(
        self, 
        user_id: uuid.UUID, 
        provider: str, 
        oauth_id: str, 
        oauth_email: str
    ) -> User:
        """Link OAuth account to existing user"""
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        user.oauth_provider = provider
        user.oauth_id = oauth_id
        user.oauth_email = oauth_email
        
        await self.session.commit()
        await self.session.refresh(user)
        return user

