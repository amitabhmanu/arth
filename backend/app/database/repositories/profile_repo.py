from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.profile import PhilosophicalProfile
from typing import Optional
import uuid


class ProfileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_session(
        self,
        session_id: uuid.UUID
    ) -> Optional[PhilosophicalProfile]:
        """Get philosophical profile for a session"""
        result = await self.session.execute(
            select(PhilosophicalProfile).where(
                PhilosophicalProfile.session_id == session_id
            )
        )
        return result.scalar_one_or_none()
    
    async def create(
        self,
        session_id: uuid.UUID,
        alignment_scores: Optional[dict] = None,
        choice_patterns: Optional[list] = None,
        dominant_traditions: Optional[list] = None
    ) -> PhilosophicalProfile:
        """Create a new philosophical profile"""
        if alignment_scores is None:
            alignment_scores = {}
        if choice_patterns is None:
            choice_patterns = []
        if dominant_traditions is None:
            dominant_traditions = []
        
        profile = PhilosophicalProfile(
            id=uuid.uuid4(),
            session_id=session_id,
            alignment_scores=alignment_scores,
            choice_patterns=choice_patterns,
            dominant_traditions=dominant_traditions
        )
        self.session.add(profile)
        await self.session.commit()
        await self.session.refresh(profile)
        return profile
    
    async def update(
        self,
        profile_id: uuid.UUID,
        updates: dict
    ) -> Optional[PhilosophicalProfile]:
        """Update philosophical profile"""
        result = await self.session.execute(
            select(PhilosophicalProfile).where(PhilosophicalProfile.id == profile_id)
        )
        profile = result.scalar_one_or_none()
        
        if not profile:
            return None
        
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        await self.session.commit()
        await self.session.refresh(profile)
        return profile

