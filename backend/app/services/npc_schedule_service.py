from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.npc_schedule_repo import NPCScheduleRepository
from app.database.repositories.npc_repo import NPCRepository
from uuid import UUID


class NPCScheduleService:
    # Default routines for different NPC types
    DEFAULT_ROUTINES = {
        'merchant': {
            'morning': {'region_id': None, 'location_id': None, 'activity': 'traveling'},
            'afternoon': {'region_id': 'coastal_cities', 'location_id': 'market_square', 'activity': 'trading'},
            'evening': {'region_id': 'coastal_cities', 'location_id': 'harbor', 'activity': 'resting'},
            'night': {'region_id': 'coastal_cities', 'location_id': 'inn', 'activity': 'sleeping'}
        },
        'scholar': {
            'morning': {'region_id': 'mountain_monasteries', 'location_id': 'library', 'activity': 'studying'},
            'afternoon': {'region_id': 'mountain_monasteries', 'location_id': 'meditation_hall', 'activity': 'teaching'},
            'evening': {'region_id': 'mountain_monasteries', 'location_id': 'garden', 'activity': 'reflecting'},
            'night': {'region_id': 'mountain_monasteries', 'location_id': 'quarters', 'activity': 'sleeping'}
        },
        'traveler': {
            'morning': {'region_id': None, 'location_id': None, 'activity': 'traveling'},
            'afternoon': {'region_id': 'open_grasslands', 'location_id': 'camp', 'activity': 'resting'},
            'evening': {'region_id': 'open_grasslands', 'location_id': 'fire_circle', 'activity': 'storytelling'},
            'night': {'region_id': 'open_grasslands', 'location_id': 'camp', 'activity': 'sleeping'}
        },
        'guardian': {
            'morning': {'region_id': 'mountain_monasteries', 'location_id': 'gate', 'activity': 'patrolling'},
            'afternoon': {'region_id': 'mountain_monasteries', 'location_id': 'gate', 'activity': 'guarding'},
            'evening': {'region_id': 'mountain_monasteries', 'location_id': 'gate', 'activity': 'patrolling'},
            'night': {'region_id': 'mountain_monasteries', 'location_id': 'gate', 'activity': 'guarding'}
        }
    }
    
    def __init__(
        self,
        schedule_repo: NPCScheduleRepository,
        npc_repo: NPCRepository
    ):
        self.schedule_repo = schedule_repo
        self.npc_repo = npc_repo
    
    async def get_npc_location(
        self,
        session_id: UUID,
        npc_id: UUID,
        current_phase: str
    ) -> Dict[str, Any]:
        """Get current location of an NPC based on schedule"""
        schedule = await self.schedule_repo.get_by_npc(npc_id)
        
        if not schedule:
            # Create default schedule if it doesn't exist
            npc = await self.npc_repo.get_npc_by_id(npc_id)
            if not npc:
                raise ValueError(f"NPC {npc_id} not found")
            
            default_routine = self.DEFAULT_ROUTINES.get(npc.npc_type, {})
            schedule = await self.schedule_repo.create(
                session_id=session_id,
                npc_id=npc_id,
                routine=default_routine,
                current_phase=current_phase
            )
        
        # Get location for current phase
        routine = schedule.routine or {}
        phase_location = routine.get(current_phase, {})
        
        # Update schedule if phase changed
        if schedule.current_phase != current_phase:
            await self.schedule_repo.update(
                schedule.id,
                {
                    "current_phase": current_phase,
                    "current_location": self._format_location(
                        phase_location.get('region_id'),
                        phase_location.get('location_id')
                    )
                }
            )
            schedule.current_phase = current_phase
            schedule.current_location = self._format_location(
                phase_location.get('region_id'),
                phase_location.get('location_id')
            )
        
        return {
            "npc_id": str(npc_id),
            "current_phase": current_phase,
            "region_id": phase_location.get('region_id'),
            "location_id": phase_location.get('location_id'),
            "activity": phase_location.get('activity', 'unknown'),
            "is_available": phase_location.get('region_id') is not None,
            "schedule_id": str(schedule.id)
        }
    
    async def get_all_npc_locations(
        self,
        session_id: UUID,
        current_phase: str,
        region_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get locations of all NPCs for current phase"""
        schedules = await self.schedule_repo.get_by_session(session_id)
        
        locations = {}
        for schedule in schedules:
            routine = schedule.routine or {}
            phase_location = routine.get(current_phase, {})
            
            # Filter by region if specified
            if region_id and phase_location.get('region_id') != region_id:
                continue
            
            npc = await self.npc_repo.get_npc_by_id(schedule.npc_id)
            if not npc:
                continue
            
            locations[str(schedule.npc_id)] = {
                "npc_id": str(schedule.npc_id),
                "npc_name": npc.name,
                "npc_type": npc.npc_type,
                "region_id": phase_location.get('region_id'),
                "location_id": phase_location.get('location_id'),
                "activity": phase_location.get('activity', 'unknown'),
                "is_available": phase_location.get('region_id') is not None
            }
        
        return {
            "current_phase": current_phase,
            "npc_locations": locations,
            "total_npcs": len(locations),
            "available_npcs": len([l for l in locations.values() if l["is_available"]])
        }
    
    async def update_npc_routine(
        self,
        npc_id: UUID,
        routine: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an NPC's routine"""
        schedule = await self.schedule_repo.get_by_npc(npc_id)
        if not schedule:
            raise ValueError("Schedule not found")
        
        updated = await self.schedule_repo.update(
            schedule.id,
            {"routine": routine}
        )
        
        if not updated:
            raise ValueError("Failed to update schedule")
        
        return {
            "npc_id": str(npc_id),
            "routine": updated.routine,
            "message": "Routine updated successfully"
        }
    
    async def initialize_npc_schedule(
        self,
        session_id: UUID,
        npc_id: UUID
    ) -> Dict[str, Any]:
        """Initialize schedule for an NPC based on their type"""
        npc = await self.npc_repo.get_npc_by_id(npc_id)
        if not npc:
            raise ValueError(f"NPC {npc_id} not found")
        
        default_routine = self.DEFAULT_ROUTINES.get(npc.npc_type, {})
        
        schedule = await self.schedule_repo.get_or_create(
            session_id=session_id,
            npc_id=npc_id,
            default_routine=default_routine
        )
        
        return {
            "npc_id": str(npc_id),
            "npc_name": npc.name,
            "npc_type": npc.npc_type,
            "routine": schedule.routine,
            "current_location": schedule.current_location
        }
    
    def _format_location(self, region_id: Optional[str], location_id: Optional[str]) -> Optional[str]:
        """Format location as region_id:location_id"""
        if not region_id:
            return None
        if location_id:
            return f"{region_id}:{location_id}"
        return region_id

