from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.attention_progression import AttentionProgression
from typing import Optional, List
import uuid


class AttentionProgressionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        base_points: int = 7,
        bonus_points: int = 0,
        progression_level: int = 1,
        unlocked_achievements: List[str] = None
    ) -> AttentionProgression:
        """Create a new attention progression"""
        if unlocked_achievements is None:
            unlocked_achievements = []
        
        total_points = base_points + bonus_points
        
        progression = AttentionProgression(
            id=uuid.uuid4(),
            session_id=session_id,
            base_points=base_points,
            bonus_points=bonus_points,
            total_points=total_points,
            progression_level=progression_level,
            unlocked_achievements=unlocked_achievements
        )
        self.session.add(progression)
        await self.session.commit()
        await self.session.refresh(progression)
        return progression
    
    async def get_by_session(
        self,
        session_id: uuid.UUID
    ) -> Optional[AttentionProgression]:
        """Get attention progression by session"""
        result = await self.session.execute(
            select(AttentionProgression).where(
                AttentionProgression.session_id == session_id
            )
        )
        return result.scalar_one_or_none()
    
    async def update(
        self,
        progression_id: uuid.UUID,
        updates: dict
    ) -> Optional[AttentionProgression]:
        """Update attention progression"""
        progression = await self.session.get(AttentionProgression, progression_id)
        if not progression:
            return None
        
        for key, value in updates.items():
            if hasattr(progression, key):
                setattr(progression, key, value)
        
        # Recalculate total_points if base_points or bonus_points changed
        if 'base_points' in updates or 'bonus_points' in updates:
            progression.total_points = progression.base_points + progression.bonus_points
        
        await self.session.commit()
        await self.session.refresh(progression)
        return progression
    
    async def get_or_create(
        self,
        session_id: uuid.UUID
    ) -> AttentionProgression:
        """Get existing progression or create new one"""
        progression = await self.get_by_session(session_id)
        if not progression:
            progression = await self.create(session_id)
        return progression

