from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.time_repo import TimeAllocationRepository
from app.database.repositories.attention_progression_repo import AttentionProgressionRepository
from app.models.time import TimeAllocation
from typing import Optional
from uuid import UUID
from datetime import date, datetime, timezone


class TimeService:
    def __init__(self, session: AsyncSession):
        self.time_repo = TimeAllocationRepository(session)
        self.progression_repo = AttentionProgressionRepository(session)
    
    async def get_time_allocation(
        self,
        session_id: str,
        allocation_date: Optional[date] = None
    ) -> Optional[TimeAllocation]:
        """Get time allocation for a session and date"""
        if not allocation_date:
            allocation_date = date.today()
        
        return await self.time_repo.get_by_date(
            UUID(session_id),
            allocation_date
        )
    
    async def create_time_allocation(
        self,
        session_id: str,
        allocation_date: Optional[date] = None
    ) -> TimeAllocation:
        """Create a new time allocation with progression-based points"""
        if not allocation_date:
            allocation_date = date.today()
        
        # Get total points from progression system
        progression = await self.progression_repo.get_or_create(UUID(session_id))
        total_points = progression.total_points
        
        return await self.time_repo.create(
            session_id=UUID(session_id),
            allocation_date=allocation_date,
            total_attention_points=total_points,
            used_attention_points=0,
            activities=[]
        )
    
    async def allocate_activity(
        self,
        session_id: str,
        activity_type: str,
        cost: int,
        region_id: Optional[str] = None,
        mentor_id: Optional[str] = None,
        location_id: Optional[str] = None
    ) -> TimeAllocation:
        """Allocate an activity and deduct attention points"""
        today = date.today()
        allocation = await self.get_time_allocation(session_id, today)
        
        if not allocation:
            allocation = await self.create_time_allocation(session_id, today)
        
        if allocation.used_attention_points + cost > allocation.total_attention_points:
            raise ValueError("Insufficient attention points")
        
        # Update used points
        new_used = allocation.used_attention_points + cost
        
        # Add activity to log
        activities = list(allocation.activities) if allocation.activities else []
        activities.append({
            "id": f"act_{len(activities) + 1}",
            "type": activity_type,
            "cost": cost,
            "region_id": region_id,
            "mentor_id": mentor_id,
            "location_id": location_id,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return await self.time_repo.update(allocation.id, {
            "used_attention_points": new_used,
            "activities": activities
        })
    
    async def check_can_perform_activity(
        self,
        session_id: str,
        cost: int
    ) -> bool:
        """Check if an activity can be performed with available points"""
        today = date.today()
        allocation = await self.get_time_allocation(session_id, today)
        
        if not allocation:
            allocation = await self.create_time_allocation(session_id, today)
        
        return allocation.used_attention_points + cost <= allocation.total_attention_points
    
    async def reset_day(
        self,
        session_id: str,
        new_date: Optional[date] = None
    ) -> TimeAllocation:
        """Reset attention points for a new day"""
        if not new_date:
            new_date = date.today()
        
        # Create new allocation for the new date
        return await self.create_time_allocation(session_id, new_date)
    
    async def get_progression(
        self,
        session_id: str
    ) -> dict:
        """Get attention point progression information"""
        progression = await self.progression_repo.get_or_create(UUID(session_id))
        return {
            "base_points": progression.base_points,
            "bonus_points": progression.bonus_points,
            "total_points": progression.total_points,
            "progression_level": progression.progression_level,
            "unlocked_achievements": progression.unlocked_achievements or []
        }

