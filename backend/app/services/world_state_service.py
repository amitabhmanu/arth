from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.world_state_repo import WorldStateRepository
from app.models.world_state import WorldState
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime, timezone
import copy


class WorldStateService:
    def __init__(self, session: AsyncSession):
        self.world_state_repo = WorldStateRepository(session)
    
    async def get_world_state(self, session_id: str) -> Optional[WorldState]:
        """Get world state for a session"""
        return await self.world_state_repo.get_by_session(UUID(session_id))
    
    async def create_world_state(self, session_id: str) -> WorldState:
        """Create a new world state for a session"""
        return await self.world_state_repo.create(
            session_id=UUID(session_id),
            global_state={},
            consequence_queue=[]
        )
    
    async def update_world_state(
        self,
        session_id: str,
        consequences: List[Dict[str, Any]]
    ) -> WorldState:
        """Update world state with consequences"""
        world_state = await self.get_world_state(session_id)
        if not world_state:
            world_state = await self.create_world_state(session_id)
        
        # Store previous state for history
        previous_state = copy.deepcopy(world_state.global_state)
        
        # Apply immediate consequences
        immediate = [c for c in consequences if c.get('type') == 'immediate']
        for cons in immediate:
            self._apply_consequence(world_state, cons)
        
        # Queue delayed consequences
        delayed = [c for c in consequences if c.get('type') != 'immediate']
        current_queue = list(world_state.consequence_queue) if world_state.consequence_queue else []
        current_queue.extend(delayed)
        
        # Record history for immediate consequences
        if immediate:
            await self.world_state_repo.add_history(
                world_state_id=world_state.id,
                change_type='immediate',
                previous_state=previous_state,
                new_state=copy.deepcopy(world_state.global_state),
                trigger='player_choice'
            )
        
        return await self.world_state_repo.update(world_state.id, {
            "global_state": world_state.global_state,
            "consequence_queue": current_queue
        })
    
    def _apply_consequence(self, world_state: WorldState, consequence: Dict[str, Any]):
        """Apply a consequence to the world state"""
        effects = consequence.get('effects', [])
        for effect in effects:
            region_id = effect.get('region_id')
            if not region_id:
                continue
            
            if region_id not in world_state.global_state:
                world_state.global_state[region_id] = {}
            
            changes = effect.get('changes', {})
            world_state.global_state[region_id].update(changes)
    
    async def process_consequence_queue(self, session_id: str) -> WorldState:
        """Process consequences in the queue that are ready"""
        world_state = await self.get_world_state(session_id)
        if not world_state:
            return await self.create_world_state(session_id)
        
        if not world_state.consequence_queue:
            return world_state
        
        current_time = datetime.now(timezone.utc)
        ready_consequences = []
        remaining_queue = []

        for cons in world_state.consequence_queue:
            scheduled_for = cons.get('scheduled_for')
            if scheduled_for:
                # Handle both Z and +00:00 formats
                if scheduled_for.endswith('Z'):
                    # Remove Z and parse
                    scheduled_time = datetime.fromisoformat(scheduled_for[:-1] + '+00:00')
                else:
                    scheduled_time = datetime.fromisoformat(scheduled_for)
                # Ensure timezone-aware
                if scheduled_time.tzinfo is None:
                    scheduled_time = scheduled_time.replace(tzinfo=timezone.utc)
                if scheduled_time <= current_time:
                    ready_consequences.append(cons)
                else:
                    remaining_queue.append(cons)
            else:
                # No scheduled time means it's ready
                ready_consequences.append(cons)
        
        # Apply ready consequences
        if ready_consequences:
            previous_state = copy.deepcopy(world_state.global_state)
            for cons in ready_consequences:
                self._apply_consequence(world_state, cons)
            
            # Record history
            await self.world_state_repo.add_history(
                world_state_id=world_state.id,
                change_type=ready_consequences[0].get('type', 'short_term'),
                previous_state=previous_state,
                new_state=copy.deepcopy(world_state.global_state),
                trigger='time_passage'
            )
        
        return await self.world_state_repo.update(world_state.id, {
            "global_state": world_state.global_state,
            "consequence_queue": remaining_queue
        })

