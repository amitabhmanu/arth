from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.time import TimeAllocation
from typing import Optional, List
import uuid
from datetime import date, datetime


class TimeAllocationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        allocation_date: date,
        total_attention_points: int = 7,  # Increased from 5
        used_attention_points: int = 0,
        activities: List[dict] = None
    ) -> TimeAllocation:
        """Create a new time allocation"""
        if activities is None:
            activities = []
        
        time_allocation = TimeAllocation(
            id=uuid.uuid4(),
            session_id=session_id,
            allocation_date=allocation_date,
            total_attention_points=total_attention_points,
            used_attention_points=used_attention_points,
            activities=activities
        )
        self.session.add(time_allocation)
        await self.session.commit()
        await self.session.refresh(time_allocation)
        return time_allocation
    
    async def get_by_date(
        self,
        session_id: uuid.UUID,
        allocation_date: date
    ) -> Optional[TimeAllocation]:
        """Get time allocation by session and date"""
        result = await self.session.execute(
            select(TimeAllocation).where(
                TimeAllocation.session_id == session_id,
                TimeAllocation.allocation_date == allocation_date
            )
        )
        return result.scalar_one_or_none()
    
    async def get_latest(
        self,
        session_id: uuid.UUID
    ) -> Optional[TimeAllocation]:
        """Get latest time allocation for a session"""
        result = await self.session.execute(
            select(TimeAllocation)
            .where(TimeAllocation.session_id == session_id)
            .order_by(desc(TimeAllocation.allocation_date))
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID
    ) -> List[TimeAllocation]:
        """Get all time allocations for a session"""
        result = await self.session.execute(
            select(TimeAllocation)
            .where(TimeAllocation.session_id == session_id)
            .order_by(desc(TimeAllocation.allocation_date))
        )
        return list(result.scalars().all())
    
    async def update(
        self,
        time_allocation_id: uuid.UUID,
        updates: dict
    ) -> Optional[TimeAllocation]:
        """Update time allocation"""
        time_allocation = await self.session.get(TimeAllocation, time_allocation_id)
        if not time_allocation:
            return None
        
        for key, value in updates.items():
            if hasattr(time_allocation, key):
                setattr(time_allocation, key, value)
        
        await self.session.commit()
        await self.session.refresh(time_allocation)
        return time_allocation

