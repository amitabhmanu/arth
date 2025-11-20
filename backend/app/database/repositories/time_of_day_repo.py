from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.time_of_day import TimeOfDay
from typing import Optional
import uuid
from datetime import datetime, timezone


class TimeOfDayRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_session(self, session_id: uuid.UUID) -> Optional[TimeOfDay]:
        """Get time of day state for a session"""
        result = await self.session.execute(
            select(TimeOfDay).where(TimeOfDay.session_id == session_id)
        )
        return result.scalar_one_or_none()
    
    async def create(
        self,
        session_id: uuid.UUID,
        current_phase: str = 'morning',
        day_number: int = 1,
        phase_number: int = 0
    ) -> TimeOfDay:
        """Create a new time of day state"""
        time_of_day = TimeOfDay(
            id=uuid.uuid4(),
            session_id=session_id,
            current_phase=current_phase,
            day_number=day_number,
            phase_number=phase_number,
            phase_started_at=datetime.now(timezone.utc),
            activities_in_phase=[]
        )
        self.session.add(time_of_day)
        await self.session.commit()
        await self.session.refresh(time_of_day)
        return time_of_day
    
    async def get_or_create(
        self,
        session_id: uuid.UUID
    ) -> TimeOfDay:
        """Get existing time of day or create new one"""
        time_of_day = await self.get_by_session(session_id)
        if not time_of_day:
            time_of_day = await self.create(session_id)
        return time_of_day
    
    async def update(
        self,
        session_id: uuid.UUID,
        updates: dict
    ) -> Optional[TimeOfDay]:
        """Update time of day state"""
        time_of_day = await self.get_by_session(session_id)
        if not time_of_day:
            return None
        
        for key, value in updates.items():
            if hasattr(time_of_day, key):
                setattr(time_of_day, key, value)
        
        await self.session.commit()
        await self.session.refresh(time_of_day)
        return time_of_day

