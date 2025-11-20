from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.time_of_day_repo import TimeOfDayRepository
from uuid import UUID
from datetime import datetime, timezone


class TimeOfDayService:
    # Phase definitions
    PHASES = ['morning', 'afternoon', 'evening', 'night']
    
    # Activities available in each phase
    PHASE_ACTIVITIES = {
        'morning': ['dialogue', 'exploration', 'study', 'meditation', 'travel'],
        'afternoon': ['dialogue', 'exploration', 'study', 'creation', 'community_service', 'travel'],
        'evening': ['dialogue', 'reflection', 'creation', 'observation', 'travel'],
        'night': ['reflection', 'meditation', 'observation']
    }
    
    # Phase descriptions
    PHASE_DESCRIPTIONS = {
        'morning': 'A new day begins. The world awakens with fresh possibilities.',
        'afternoon': 'The day reaches its peak. Activity and engagement fill the air.',
        'evening': 'The day winds down. Time for reflection and deeper contemplation.',
        'night': 'Darkness falls. The world grows quiet, inviting introspection.'
    }
    
    def __init__(self, time_of_day_repo: TimeOfDayRepository):
        self.time_of_day_repo = time_of_day_repo
    
    async def get_current_time(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Get current time of day state"""
        time_of_day = await self.time_of_day_repo.get_or_create(session_id)
        
        return {
            "current_phase": time_of_day.current_phase,
            "day_number": time_of_day.day_number,
            "phase_number": time_of_day.phase_number,
            "phase_started_at": time_of_day.phase_started_at.isoformat() if time_of_day.phase_started_at else None,
            "activities_in_phase": time_of_day.activities_in_phase,
            "available_activities": self.PHASE_ACTIVITIES.get(time_of_day.current_phase, []),
            "phase_description": self.PHASE_DESCRIPTIONS.get(time_of_day.current_phase, ''),
            "next_phase": self._get_next_phase(time_of_day.current_phase),
            "is_last_phase": time_of_day.phase_number >= 3
        }
    
    async def advance_phase(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Advance to the next phase of the day"""
        time_of_day = await self.time_of_day_repo.get_or_create(session_id)
        
        current_phase_index = self.PHASES.index(time_of_day.current_phase)
        new_phase_number = time_of_day.phase_number + 1
        
        # If we've completed all phases, advance to next day
        if new_phase_number > 3:
            new_day = time_of_day.day_number + 1
            new_phase = 'morning'
            new_phase_number = 0
        else:
            new_day = time_of_day.day_number
            new_phase = self.PHASES[new_phase_number]
        
        updated = await self.time_of_day_repo.update(
            session_id,
            {
                "current_phase": new_phase,
                "day_number": new_day,
                "phase_number": new_phase_number,
                "phase_started_at": datetime.now(timezone.utc),
                "activities_in_phase": []
            }
        )
        
        if not updated:
            raise ValueError("Failed to advance phase")
        
        return {
            "current_phase": updated.current_phase,
            "day_number": updated.day_number,
            "phase_number": updated.phase_number,
            "phase_started_at": updated.phase_started_at.isoformat() if updated.phase_started_at else None,
            "available_activities": self.PHASE_ACTIVITIES.get(updated.current_phase, []),
            "phase_description": self.PHASE_DESCRIPTIONS.get(updated.current_phase, ''),
            "is_new_day": new_day > time_of_day.day_number
        }
    
    async def record_activity(
        self,
        session_id: UUID,
        activity_type: str,
        activity_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Record an activity in the current phase"""
        time_of_day = await self.time_of_day_repo.get_or_create(session_id)
        
        activities = list(time_of_day.activities_in_phase) if time_of_day.activities_in_phase else []
        activities.append({
            "type": activity_type,
            "data": activity_data or {},
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        updated = await self.time_of_day_repo.update(
            session_id,
            {"activities_in_phase": activities}
        )
        
        if not updated:
            raise ValueError("Failed to record activity")
        
        return {
            "current_phase": updated.current_phase,
            "activities_in_phase": updated.activities_in_phase
        }
    
    def is_activity_available(
        self,
        activity_type: str,
        current_phase: str
    ) -> bool:
        """Check if an activity is available in the current phase"""
        available = self.PHASE_ACTIVITIES.get(current_phase, [])
        return activity_type in available
    
    def _get_next_phase(self, current_phase: str) -> str:
        """Get the next phase after current"""
        try:
            current_index = self.PHASES.index(current_phase)
            if current_index < len(self.PHASES) - 1:
                return self.PHASES[current_index + 1]
            else:
                return 'morning'  # Next day starts with morning
        except ValueError:
            return 'morning'

