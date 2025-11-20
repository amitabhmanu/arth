from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.world_state import WorldState, StateHistory
from typing import Optional, List, Dict, Any
import uuid
from datetime import datetime


class WorldStateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        global_state: Dict[str, Any] = None,
        consequence_queue: List[Dict[str, Any]] = None
    ) -> WorldState:
        """Create a new world state"""
        if global_state is None:
            global_state = {}
        if consequence_queue is None:
            consequence_queue = []
        
        world_state = WorldState(
            id=uuid.uuid4(),
            session_id=session_id,
            global_state=global_state,
            consequence_queue=consequence_queue
        )
        self.session.add(world_state)
        await self.session.commit()
        await self.session.refresh(world_state)
        return world_state
    
    async def get_by_session(self, session_id: uuid.UUID) -> Optional[WorldState]:
        """Get world state by session ID"""
        result = await self.session.execute(
            select(WorldState).where(WorldState.session_id == session_id)
        )
        return result.scalar_one_or_none()
    
    async def update(
        self,
        world_state_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[WorldState]:
        """Update world state"""
        world_state = await self.session.get(WorldState, world_state_id)
        if not world_state:
            return None
        
        for key, value in updates.items():
            if hasattr(world_state, key):
                setattr(world_state, key, value)
        
        await self.session.commit()
        await self.session.refresh(world_state)
        return world_state
    
    async def add_history(
        self,
        world_state_id: uuid.UUID,
        change_type: str,
        previous_state: Optional[Dict[str, Any]],
        new_state: Dict[str, Any],
        trigger: str
    ) -> StateHistory:
        """Add state history entry"""
        history = StateHistory(
            id=uuid.uuid4(),
            world_state_id=world_state_id,
            change_type=change_type,
            previous_state=previous_state,
            new_state=new_state,
            trigger=trigger
        )
        self.session.add(history)
        await self.session.commit()
        await self.session.refresh(history)
        return history
    
    async def get_history(
        self,
        world_state_id: uuid.UUID,
        limit: int = 50
    ) -> List[StateHistory]:
        """Get state history for a world state"""
        result = await self.session.execute(
            select(StateHistory)
            .where(StateHistory.world_state_id == world_state_id)
            .order_by(StateHistory.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

