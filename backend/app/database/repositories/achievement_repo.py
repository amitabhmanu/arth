from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.achievement import Achievement
from typing import Optional, List
import uuid
from datetime import datetime


class AchievementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        achievement_type: str,
        metadata: dict = None
    ) -> Achievement:
        """Create a new achievement"""
        if metadata is None:
            metadata = {}
        
        achievement = Achievement(
            id=uuid.uuid4(),
            session_id=session_id,
            achievement_type=achievement_type,
            achievement_metadata=metadata
        )
        self.session.add(achievement)
        await self.session.commit()
        await self.session.refresh(achievement)
        return achievement
    
    async def get_by_type(
        self,
        session_id: uuid.UUID,
        achievement_type: str
    ) -> Optional[Achievement]:
        """Get achievement by session and type"""
        result = await self.session.execute(
            select(Achievement).where(
                Achievement.session_id == session_id,
                Achievement.achievement_type == achievement_type
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID
    ) -> List[Achievement]:
        """Get all achievements for a session"""
        result = await self.session.execute(
            select(Achievement)
            .where(Achievement.session_id == session_id)
            .order_by(desc(Achievement.unlocked_at))
        )
        return list(result.scalars().all())
    
    async def has_achievement(
        self,
        session_id: uuid.UUID,
        achievement_type: str
    ) -> bool:
        """Check if session has a specific achievement"""
        achievement = await self.get_by_type(session_id, achievement_type)
        return achievement is not None

