from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.session_repo import SessionRepository
from pathlib import Path
import json
import logging
from uuid import UUID
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class LocationEventService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self._events_cache = {}
        self._load_location_events()
    
    def _load_location_events(self):
        """Load location event definitions from JSON files"""
        events_dir = Path(__file__).parent.parent.parent / "data" / "location_events"
        
        if not events_dir.exists():
            logger.warning(f"Location events directory not found: {events_dir}")
            return
        
        for event_file in events_dir.glob("*.json"):
            try:
                with open(event_file, 'r', encoding='utf-8') as f:
                    event_data = json.load(f)
                    location_id = event_data.get("location_id")
                    if location_id:
                        self._events_cache[location_id] = event_data.get("events", [])
            except Exception as e:
                logger.error(f"Error loading location event file {event_file}: {e}")
    
    async def check_location_events(
        self,
        location_id: str,
        visit_count: int,
        session_id: str
    ) -> List[Dict[str, Any]]:
        """Check if any events should trigger for this location visit"""
        triggered_events = []
        events = self._events_cache.get(location_id, [])
        
        # Get already triggered events from location state
        # This will be checked via the location_state in region_service
        # For now, we'll check triggers and let region_service handle duplicate prevention
        
        for event in events:
            trigger = event.get("trigger", {})
            required_count = trigger.get("visit_count")
            one_time = trigger.get("one_time", False)
            
            if required_count and visit_count >= required_count:
                triggered_events.append(event)
        
        return triggered_events
    
    async def process_event_effects(
        self,
        event: Dict[str, Any],
        session_id: str,
        location_id: str
    ) -> Dict[str, Any]:
        """Process the effects of a triggered event"""
        effects = event.get("effects", {})
        results = {
            "unlocks": [],
            "journal_created": False,
            "investigations_triggered": []
        }
        
        # Handle unlocks
        unlocks = effects.get("unlocks", [])
        if unlocks:
            # Store unlocks in session game_state
            session_repo = SessionRepository(self.db)
            session = await session_repo.get_by_id(UUID(session_id))
            
            if session:
                game_state = session.game_state or {}
                if "unlocks" not in game_state:
                    game_state["unlocks"] = {}
                
                for unlock_id in unlocks:
                    game_state["unlocks"][unlock_id] = {
                        "unlocked_at": datetime.now(timezone.utc).isoformat(),
                        "source": f"location:{location_id}",
                        "event": event.get("id")
                    }
                
                await session_repo.update(UUID(session_id), {"game_state": game_state})
                results["unlocks"] = unlocks
        
        # Handle investigation triggers
        investigation_triggers = effects.get("investigation_trigger", [])
        if investigation_triggers:
            results["investigations_triggered"] = investigation_triggers
        
        return results

