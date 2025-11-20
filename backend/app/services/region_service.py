from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.region_repo import RegionRepository
from app.models.region import RegionState, LocationState
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime, timezone


class RegionService:
    def __init__(self, session: AsyncSession):
        self.region_repo = RegionRepository(session)
    
    async def get_region_state(
        self,
        session_id: str,
        region_id: str
    ) -> Optional[RegionState]:
        """Get region state for a session and region"""
        return await self.region_repo.get_by_region(
            UUID(session_id),
            region_id
        )
    
    async def create_region_state(
        self,
        session_id: str,
        region_id: str
    ) -> RegionState:
        """Create a new region state"""
        return await self.region_repo.create(
            session_id=UUID(session_id),
            region_id=region_id,
            region_state={},
            visual_changes=[]
        )
    
    async def update_region_state(
        self,
        session_id: str,
        region_id: str,
        changes: Dict[str, Any],
        visual_change: Optional[Dict[str, Any]] = None
    ) -> RegionState:
        """Update region state with changes"""
        region_state = await self.get_region_state(session_id, region_id)
        if not region_state:
            region_state = await self.create_region_state(session_id, region_id)
        
        # Update region state
        current_state = dict(region_state.region_state) if region_state.region_state else {}
        current_state.update(changes)
        
        # Add visual change if provided
        visual_changes = list(region_state.visual_changes) if region_state.visual_changes else []
        if visual_change:
            visual_changes.append({
                "id": f"change_{len(visual_changes) + 1}",
                "description": visual_change.get("description", ""),
                "visual_indicator": visual_change.get("visual_indicator", ""),
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        return await self.region_repo.update(region_state.id, {
            "region_state": current_state,
            "visual_changes": visual_changes
        })
    
    async def visit_location(
        self,
        session_id: str,
        region_id: str,
        location_id: str,
        db: Optional[AsyncSession] = None
    ) -> tuple[LocationState, List[Dict[str, Any]]]:
        """Track a location visit and return triggered events"""
        from app.services.location_event_service import LocationEventService
        
        region_state = await self.get_region_state(session_id, region_id)
        if not region_state:
            region_state = await self.create_region_state(session_id, region_id)
        
        location_state = await self.region_repo.get_location_state(
            region_state.id,
            location_id
        )
        
        if not location_state:
            visit_count = 1
            current_state = {
                "visited": True,
                "visit_count": visit_count,
                "last_visited": datetime.now(timezone.utc).isoformat(),
                "triggered_events": []
            }
            location_state = await self.region_repo.create_location_state(
                region_state.id,
                location_id,
                location_state=current_state
            )
        else:
            current_state = dict(location_state.location_state) if location_state.location_state else {}
            visit_count = current_state.get("visit_count", 0) + 1
            triggered_events_list = current_state.get("triggered_events", [])
            current_state.update({
                "visited": True,
                "visit_count": visit_count,
                "last_visited": datetime.now(timezone.utc).isoformat()
            })
            location_state = await self.region_repo.update_location_state(
                location_state.id,
                {"location_state": current_state}
            )
        
        # Check for location events
        new_triggered_events = []
        if db:
            event_service = LocationEventService(db)
            all_events = await event_service.check_location_events(
                location_id,
                visit_count,
                session_id
            )
            
            # Filter out already triggered one-time events
            triggered_events_list = current_state.get("triggered_events", [])
            for event in all_events:
                event_id = event.get("id")
                trigger = event.get("trigger", {})
                one_time = trigger.get("one_time", False)
                
                # If one-time event and already triggered, skip it
                if one_time and event_id in triggered_events_list:
                    continue
                
                new_triggered_events.append(event)
        
        # Update location state with newly triggered events
        if new_triggered_events:
            current_state = dict(location_state.location_state) if location_state.location_state else {}
            triggered_events_list = current_state.get("triggered_events", [])
            for event in new_triggered_events:
                event_id = event.get("id")
                if event_id not in triggered_events_list:
                    triggered_events_list.append(event_id)
            current_state["triggered_events"] = triggered_events_list
            location_state = await self.region_repo.update_location_state(
                location_state.id,
                {"location_state": current_state}
            )
        
        return location_state, new_triggered_events
    
    async def get_all_region_states(
        self,
        session_id: str
    ) -> List[RegionState]:
        """Get all region states for a session"""
        return await self.region_repo.get_all_by_session(UUID(session_id))

