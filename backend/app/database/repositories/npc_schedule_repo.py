from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.npc_schedule import NPCSchedule
from typing import Optional, Dict, Any, List
import uuid
from datetime import datetime, timezone


class NPCScheduleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_npc(self, npc_id: uuid.UUID) -> Optional[NPCSchedule]:
        """Get schedule for a specific NPC"""
        result = await self.session.execute(
            select(NPCSchedule).where(NPCSchedule.npc_id == npc_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_session(
        self,
        session_id: uuid.UUID,
        npc_id: Optional[uuid.UUID] = None
    ) -> List[NPCSchedule]:
        """Get all schedules for a session, optionally filtered by NPC"""
        query = select(NPCSchedule).where(NPCSchedule.session_id == session_id)
        
        if npc_id:
            query = query.where(NPCSchedule.npc_id == npc_id)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def create(
        self,
        session_id: uuid.UUID,
        npc_id: uuid.UUID,
        routine: Optional[Dict[str, Any]] = None,
        current_location: Optional[str] = None,
        current_phase: str = 'morning',
        metadata: Optional[Dict[str, Any]] = None
    ) -> NPCSchedule:
        """Create a new NPC schedule"""
        schedule = NPCSchedule(
            id=uuid.uuid4(),
            session_id=session_id,
            npc_id=npc_id,
            routine=routine or {},
            current_location=current_location,
            current_phase=current_phase,
            schedule_metadata=metadata or {}
        )
        self.session.add(schedule)
        await self.session.commit()
        await self.session.refresh(schedule)
        return schedule
    
    async def get_or_create(
        self,
        session_id: uuid.UUID,
        npc_id: uuid.UUID,
        default_routine: Optional[Dict[str, Any]] = None
    ) -> NPCSchedule:
        """Get existing schedule or create new one"""
        schedule = await self.get_by_npc(npc_id)
        if not schedule:
            schedule = await self.create(
                session_id=session_id,
                npc_id=npc_id,
                routine=default_routine or {},
                current_phase='morning'
            )
        return schedule
    
    async def update(
        self,
        schedule_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[NPCSchedule]:
        """Update a schedule"""
        schedule = await self.session.get(NPCSchedule, schedule_id)
        if not schedule:
            return None
        
        for key, value in updates.items():
            if hasattr(schedule, key):
                setattr(schedule, key, value)
        
        schedule.last_updated = datetime.now(timezone.utc)
        await self.session.commit()
        await self.session.refresh(schedule)
        return schedule
    
    async def update_by_npc(
        self,
        npc_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[NPCSchedule]:
        """Update schedule by NPC ID"""
        schedule = await self.get_by_npc(npc_id)
        if not schedule:
            return None
        
        return await self.update(schedule.id, updates)

