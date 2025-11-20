from sqlalchemy.ext.asyncio import AsyncSession
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService
from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone


class ConsequenceService:
    def __init__(
        self,
        session: AsyncSession,
        world_state_service: WorldStateService,
        region_service: RegionService
    ):
        self.world_state_service = world_state_service
        self.region_service = region_service
    
    async def calculate_consequences(
        self,
        session_id: str,
        choice_id: str,
        choice_text: str,
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Calculate consequences based on player choice"""
        consequences = []
        
        # Example: Immediate consequence for helping
        if "help" in choice_text.lower() or "assist" in choice_text.lower():
            consequences.append({
                "id": f"cons_{choice_id}_immediate",
                "type": "immediate",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": context.get("region_id", "unknown"),
                    "changes": {
                        "help_given": True,
                        "help_count": context.get("help_count", 0) + 1
                    }
                }],
                "visual_change": {
                    "description": "Your assistance has been noticed",
                    "visual_indicator": "help_marker"
                }
            })
        
        # Example: Short-term consequence for promises
        if "promise" in choice_text.lower() or "commit" in choice_text.lower():
            scheduled_time = datetime.now(timezone.utc) + timedelta(days=1)
            consequences.append({
                "id": f"cons_{choice_id}_short_term",
                "type": "short_term",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": context.get("region_id", "unknown"),
                    "changes": {
                        "promise_made": True,
                        "promise_fulfilled": False
                    }
                }],
                "scheduled_for": scheduled_time.isoformat() + "Z",
                "visual_change": {
                    "description": "A promise has been made",
                    "visual_indicator": "promise_marker"
                }
            })
        
        # Example: Long-term consequence for significant choices
        if "transform" in choice_text.lower() or "change everything" in choice_text.lower():
            scheduled_time = datetime.now(timezone.utc) + timedelta(weeks=1)
            consequences.append({
                "id": f"cons_{choice_id}_long_term",
                "type": "long_term",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": context.get("region_id", "unknown"),
                    "changes": {
                        "transformation_begun": True
                    }
                }],
                "scheduled_for": scheduled_time.isoformat() + "Z",
                "visual_change": {
                    "description": "The seeds of change have been planted",
                    "visual_indicator": "transformation_marker"
                }
            })
        
        # Example: Ripple effect for choices affecting multiple regions
        if "all regions" in choice_text.lower() or "everywhere" in choice_text.lower():
            consequences.append({
                "id": f"cons_{choice_id}_ripple",
                "type": "ripple",
                "trigger": "player_choice",
                "effects": [
                    {
                        "region_id": "mountain_monasteries",
                        "changes": {"ripple_effect": True}
                    },
                    {
                        "region_id": "coastal_cities",
                        "changes": {"ripple_effect": True}
                    },
                    {
                        "region_id": "open_grasslands",
                        "changes": {"ripple_effect": True}
                    }
                ],
                "visual_change": {
                    "description": "Your choice echoes across the land",
                    "visual_indicator": "ripple_marker"
                }
            })
        
        return consequences
    
    async def apply_consequences(
        self,
        session_id: str,
        consequences: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Apply consequences to world and region states"""
        applied = []
        queued = []
        
        for consequence in consequences:
            if consequence.get('type') == 'immediate':
                # Apply immediately to world state
                await self.world_state_service.update_world_state(
                    session_id,
                    [consequence]
                )
                
                # Update region states
                for effect in consequence.get('effects', []):
                    region_id = effect.get('region_id')
                    if region_id:
                        visual_change = consequence.get('visual_change')
                        await self.region_service.update_region_state(
                            session_id,
                            region_id,
                            effect.get('changes', {}),
                            visual_change
                        )
                
                applied.append(consequence)
            else:
                # Queue for later
                await self.world_state_service.update_world_state(
                    session_id,
                    [consequence]
                )
                queued.append(consequence)
        
        return {
            "applied": applied,
            "queued": queued,
            "applied_count": len(applied),
            "queued_count": len(queued)
        }

