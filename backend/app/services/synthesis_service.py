from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.synthesis_repo import SynthesisRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from uuid import UUID
import logging
import json


class SynthesisService:
    def __init__(
        self,
        synthesis_repo: SynthesisRepository,
        relationship_repo: RelationshipRepository,
        llm_service: LLMService
    ):
        self.synthesis_repo = synthesis_repo
        self.relationship_repo = relationship_repo
        self.llm_service = llm_service
    
    async def check_crisis_trigger(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Check if a synthesis crisis should be triggered"""
        # Get all relationships
        relationships = await self.relationship_repo.get_all(session_id)
        
        # Find relationships at level 3 or higher
        high_level_relationships = [
            rel for rel in relationships
            if rel.relationship_level >= 3
        ]
        
        if len(high_level_relationships) < 2:
            return {
                "should_trigger": False,
                "reason": "Not enough high-level relationships"
            }
        
        # Check for conflicting philosophies
        philosophies = {}
        for rel in high_level_relationships:
            mentor_id = rel.mentor_id
            # Get philosophy from mentor data (simplified - would need mentor service)
            philosophy = self._get_mentor_philosophy(mentor_id)
            if philosophy:
                if philosophy not in philosophies:
                    philosophies[philosophy] = []
                philosophies[philosophy].append(mentor_id)
        
        # Check if we have conflicting philosophies
        if len(philosophies) >= 2:
            # Check if "conflicting_duties" crisis already exists
            existing_crisis = await self.synthesis_repo.get_active_crisis(
                session_id,
                crisis_id="conflicting_duties"
            )
            
            if existing_crisis:
                return {
                    "should_trigger": False,
                    "reason": "Crisis already active",
                    "crisis_id": str(existing_crisis.id)
                }
            
            # Generate crisis
            crisis_data = await self.llm_service.generate_synthesis_crisis(
                session_id=str(session_id),
                crisis_id="conflicting_duties",
                conflicting_philosophies=list(philosophies.keys()),
                relationships=[rel.mentor_id for rel in high_level_relationships]
            )
            
            # Create crisis
            crisis = await self.synthesis_repo.create_crisis(
                session_id=session_id,
                crisis_id="conflicting_duties",
                crisis_type="duty_conflict",
                crisis_state=crisis_data.get("crisis_state", {}),
                conflicting_philosophies=crisis_data.get("conflicting_philosophies", [])
            )
            
            return {
                "should_trigger": True,
                "crisis_id": str(crisis.id),
                "crisis_type": crisis.crisis_type
            }
        
        return {
            "should_trigger": False,
            "reason": "No conflicting philosophies detected"
        }
    
    async def get_crises(
        self,
        session_id: UUID,
        resolved: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Get synthesis crises for a session"""
        try:
            crises = await self.synthesis_repo.get_crises(
                session_id=session_id,
                resolved=resolved
            )
            
            # If no crises, return empty list
            if not crises:
                return {"crises": []}
            
            crises_list = []
            for crisis in crises:
                try:
                    # Safely access all fields with defaults
                    crisis_id = str(getattr(crisis, 'crisis_id', '')) if getattr(crisis, 'crisis_id', None) else ''
                    crisis_type = str(getattr(crisis, 'crisis_type', '')) if getattr(crisis, 'crisis_type', None) else ''
                    
                    # Handle JSONB fields - ensure they're JSON-serializable
                    crisis_state = getattr(crisis, 'crisis_state', None)
                    if crisis_state is None:
                        crisis_state = {}
                    elif isinstance(crisis_state, str):
                        # If it's a string, try to parse it
                        try:
                            crisis_state = json.loads(crisis_state)
                        except:
                            crisis_state = {}
                    elif not isinstance(crisis_state, dict):
                        crisis_state = {}
                    
                    conflicting_philosophies = getattr(crisis, 'conflicting_philosophies', None)
                    if conflicting_philosophies is None:
                        conflicting_philosophies = []
                    elif isinstance(conflicting_philosophies, str):
                        try:
                            conflicting_philosophies = json.loads(conflicting_philosophies)
                        except:
                            conflicting_philosophies = []
                    elif not isinstance(conflicting_philosophies, list):
                        conflicting_philosophies = []
                    
                    player_resolution = getattr(crisis, 'player_resolution', None)
                    if player_resolution is not None and isinstance(player_resolution, str):
                        try:
                            player_resolution = json.loads(player_resolution)
                        except:
                            player_resolution = None
                    
                    # Handle datetime fields safely
                    triggered_at = getattr(crisis, 'triggered_at', None)
                    triggered_at_str = None
                    if triggered_at is not None:
                        try:
                            triggered_at_str = triggered_at.isoformat()
                        except (AttributeError, ValueError):
                            triggered_at_str = None
                    
                    resolved_at = getattr(crisis, 'resolved_at', None)
                    resolved_at_str = None
                    if resolved_at is not None:
                        try:
                            resolved_at_str = resolved_at.isoformat()
                        except (AttributeError, ValueError):
                            resolved_at_str = None
                    
                    crises_list.append({
                        "id": str(getattr(crisis, 'id', '')),
                        "crisis_id": crisis_id,
                        "crisis_type": crisis_type,
                        "crisis_state": crisis_state,
                        "conflicting_philosophies": conflicting_philosophies,
                        "player_resolution": player_resolution,
                        "triggered_at": triggered_at_str,
                        "resolved_at": resolved_at_str
                    })
                except Exception as e:
                    # Log the error but continue processing other crises
                    logging.error(f"Error serializing crisis {getattr(crisis, 'id', 'unknown')}: {str(e)}", exc_info=True)
                    continue
            
            return {
                "crises": crises_list
            }
        except Exception as e:
            logging.error(f"Error getting crises: {str(e)}", exc_info=True)
            # Return empty list instead of raising to prevent 500 errors
            return {"crises": []}
    
    async def resolve_crisis(
        self,
        session_id: UUID,
        crisis_id: UUID,
        choice: str,
        reasoning: str,
        synthesis_approach: str
    ) -> Dict[str, Any]:
        """Resolve a synthesis crisis"""
        crisis = await self.synthesis_repo.get_crisis(crisis_id)
        if not crisis or crisis.session_id != session_id:
            return {
                "success": False,
                "error": "Crisis not found"
            }
        
        if crisis.resolved_at:
            return {
                "success": False,
                "error": "Crisis already resolved"
            }
        
        # Evaluate synthesis quality
        synthesis_score = await self.llm_service.evaluate_synthesis_quality(
            crisis_id=str(crisis.id),
            choice=choice,
            reasoning=reasoning,
            synthesis_approach=synthesis_approach,
            conflicting_philosophies=crisis.conflicting_philosophies
        )
        
        # Resolve crisis
        player_resolution = {
            "choice": choice,
            "reasoning": reasoning,
            "synthesis_approach": synthesis_approach,
            "synthesis_score": synthesis_score.get("score", 0.0),
            "evaluation": synthesis_score.get("evaluation", "")
        }
        
        resolved_crisis = await self.synthesis_repo.resolve_crisis(
            crisis_id=crisis_id,
            player_resolution=player_resolution
        )
        
        return {
            "success": True,
            "crisis_id": str(resolved_crisis.id),
            "synthesis_score": synthesis_score.get("score", 0.0),
            "evaluation": synthesis_score.get("evaluation", "")
        }
    
    async def check_legacy_threat_trigger(
        self,
        session_id: UUID,
        creation_repo=None,
        legacy_repo=None
    ) -> Dict[str, Any]:
        """Check if the legacy threat crisis should be triggered"""
        # Check if Act II is unlocked
        # This would need session game_state check - simplified for now
        
        # Check for creations and legacy items
        if creation_repo and legacy_repo:
            creations = await creation_repo.get_all_by_session(session_id, released="released")
            legacy_items = await legacy_repo.get_all_by_session(session_id)
            
            if len(creations) >= 2 and len(legacy_items) >= 1:
                # Check if legacy threat already exists
                existing_crisis = await self.synthesis_repo.get_active_crisis(
                    session_id,
                    crisis_id="legacy_threat"
                )
                
                if existing_crisis:
                    return {
                        "should_trigger": False,
                        "reason": "Crisis already active",
                        "crisis_id": str(existing_crisis.id)
                    }
                
                # Load legacy threat crisis definition
                import json
                from pathlib import Path
                crisis_file = Path(__file__).parent.parent.parent / "data" / "synthesis_crises" / "legacy_threat.json"
                try:
                    with open(crisis_file, 'r', encoding='utf-8') as f:
                        crisis_def = json.load(f)
                    
                    # Create crisis
                    crisis = await self.synthesis_repo.create_crisis(
                        session_id=session_id,
                        crisis_id="legacy_threat",
                        crisis_type="philosophical_conflict",
                        crisis_state=crisis_def.get("description", {}),
                        conflicting_philosophies=crisis_def.get("conflicting_philosophies", [])
                    )
                    
                    return {
                        "should_trigger": True,
                        "crisis_id": str(crisis.id),
                        "crisis_type": crisis.crisis_type
                    }
                except Exception as e:
                    return {
                        "should_trigger": False,
                        "reason": f"Failed to load crisis definition: {str(e)}"
                    }
        
        return {
            "should_trigger": False,
            "reason": "Legacy threat conditions not met"
        }
    
    async def check_paradox_crisis_trigger(
        self,
        session_id: UUID,
        investigation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check if a paradox-based synthesis crisis should be triggered"""
        from pathlib import Path
        
        # Get all relationships
        relationships = await self.relationship_repo.get_all(session_id)
        
        # Find relationships at level 3 or higher
        high_level_relationships = [
            rel for rel in relationships
            if rel.relationship_level >= 3
        ]
        
        if len(high_level_relationships) < 2:
            return {
                "should_trigger": False,
                "reason": "Not enough high-level relationships"
            }
        
        # Load paradox crisis definitions
        crises_dir = Path(__file__).parent.parent.parent / "data" / "synthesis_crises"
        paradox_crises = ["paradox_of_choice", "paradox_of_meaning", "paradox_of_self"]
        
        for crisis_id in paradox_crises:
            crisis_file = crises_dir / f"{crisis_id}.json"
            
            if not crisis_file.exists():
                continue
            
            # Check if this crisis already exists
            existing_crisis = await self.synthesis_repo.get_active_crisis(
                session_id,
                crisis_id=crisis_id
            )
            
            if existing_crisis:
                continue
            
            try:
                with open(crisis_file, 'r', encoding='utf-8') as f:
                    crisis_def = json.load(f)
                
                # Check trigger conditions
                trigger_conditions = crisis_def.get("trigger_conditions", {})
                
                # Check relationship levels
                rel_levels = trigger_conditions.get("relationship_levels", {})
                if rel_levels.get("any_mentor"):
                    req_level = rel_levels["any_mentor"]
                    if req_level.startswith(">="):
                        min_level = int(req_level.replace(">=", "").strip())
                        if not any(rel.relationship_level >= min_level for rel in high_level_relationships):
                            continue
                
                # Check investigations completed (if specified)
                if investigation_id:
                    # This would need investigation service - simplified for now
                    # In full implementation, would check if investigation_id matches
                    pass
                
                # Check if investigations_completed requirement exists
                inv_req = trigger_conditions.get("investigations_completed")
                if inv_req:
                    # This would need investigation service to check
                    # For now, skip this check
                    pass
                
                # Create crisis
                crisis = await self.synthesis_repo.create_crisis(
                    session_id=session_id,
                    crisis_id=crisis_id,
                    crisis_type="paradoxical_dilemma",
                    crisis_state={
                        "situation": crisis_def.get("situation", ""),
                        "description": crisis_def.get("description", "")
                    },
                    conflicting_philosophies=crisis_def.get("conflicting_philosophies", [])
                )
                
                return {
                    "should_trigger": True,
                    "crisis_id": str(crisis.id),
                    "crisis_type": crisis.crisis_type,
                    "crisis_definition_id": crisis_id
                }
                
            except Exception as e:
                logging.error(f"Error loading paradox crisis {crisis_id}: {e}")
                continue
        
        return {
            "should_trigger": False,
            "reason": "No paradox crisis conditions met"
        }
    
    def _get_mentor_philosophy(self, mentor_id: str) -> Optional[str]:
        """Get philosophy for a mentor (simplified - would use mentor service)"""
        philosophy_map = {
            "marcus": "stoicism",
            "kenji": "buddhism",
            "sage": "existentialism",
            "lin": "confucianism",
            "naima": "taoism",
            "asha": "virtue_ethics",
            "kofi": "ubuntu"
        }
        return philosophy_map.get(mentor_id.lower())

