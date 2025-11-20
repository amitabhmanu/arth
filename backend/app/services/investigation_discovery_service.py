from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.investigation_discovery_repo import InvestigationDiscoveryRepository
from app.database.repositories.investigation_repo import InvestigationRepository
from uuid import UUID
import random


class InvestigationDiscoveryService:
    """Service for managing investigation discovery hints and clues"""
    
    HINT_LEVELS = ['subtle', 'moderate', 'explicit']
    
    def __init__(
        self,
        discovery_repo: InvestigationDiscoveryRepository,
        investigation_repo: InvestigationRepository
    ):
        self.discovery_repo = discovery_repo
        self.investigation_repo = investigation_repo
    
    async def generate_hint(
        self,
        session_id: UUID,
        investigation_id: str,
        hint_level: str = 'moderate',
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate a hint for discovering an investigation"""
        # Check if already discovered
        existing = await self.investigation_repo.get_investigation_by_session_and_id(
            session_id,
            investigation_id
        )
        if existing:
            return {
                "hint": "You have already discovered this investigation.",
                "hint_level": hint_level,
                "already_discovered": True
            }
        
        # Check how many hints have been given
        hints_received = await self.discovery_repo.get_hints_received(session_id, investigation_id)
        attempts = await self.discovery_repo.count_discovery_attempts(session_id, investigation_id)
        
        # Generate hint based on level and context
        hint_text = self._generate_hint_text(investigation_id, hint_level, context, len(hints_received))
        
        # Record the hint
        hint_record = await self.discovery_repo.create(
            session_id=session_id,
            investigation_id=investigation_id,
            discovery_type='hint',
            discovery_data={
                "hint_text": hint_text,
                "context": context or {},
                "hint_number": len(hints_received) + 1
            },
            hint_level=hint_level
        )
        
        return {
            "hint_id": str(hint_record.id),
            "hint": hint_text,
            "hint_level": hint_level,
            "hint_number": len(hints_received) + 1,
            "total_hints": len(hints_received) + 1,
            "discovery_attempts": attempts
        }
    
    async def record_discovery_attempt(
        self,
        session_id: UUID,
        investigation_id: str,
        attempt_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Record a discovery attempt (e.g., player tried to discover but conditions not met)"""
        attempt = await self.discovery_repo.create(
            session_id=session_id,
            investigation_id=investigation_id,
            discovery_type='attempt',
            discovery_data=attempt_context or {}
        )
        
        attempts = await self.discovery_repo.count_discovery_attempts(session_id, investigation_id)
        
        return {
            "attempt_id": str(attempt.id),
            "total_attempts": attempts,
            "message": "Discovery attempt recorded"
        }
    
    async def get_discovery_history(
        self,
        session_id: UUID,
        investigation_id: str
    ) -> Dict[str, Any]:
        """Get discovery history for an investigation"""
        discovery_records = await self.discovery_repo.get_by_investigation(session_id, investigation_id)
        hints = await self.discovery_repo.get_hints_received(session_id, investigation_id)
        attempts = await self.discovery_repo.count_discovery_attempts(session_id, investigation_id)
        
        return {
            "investigation_id": investigation_id,
            "total_hints": len(hints),
            "total_attempts": attempts,
            "hints": [
                {
                    "hint_id": str(h.id),
                    "hint_level": h.hint_level,
                    "hint_text": h.discovery_data.get("hint_text", ""),
                    "created_at": h.created_at.isoformat() if h.created_at else None
                }
                for h in hints
            ],
            "discovery_timeline": [
                {
                    "type": r.discovery_type,
                    "data": r.discovery_data,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "was_successful": r.was_successful
                }
                for r in discovery_records
            ]
        }
    
    def _generate_hint_text(
        self,
        investigation_id: str,
        hint_level: str,
        context: Optional[Dict[str, Any]],
        hint_number: int
    ) -> str:
        """Generate hint text based on investigation and context"""
        # Base hints for different investigations
        hint_templates = {
            'ship_of_theseus': {
                'subtle': [
                    "You notice something changing, yet remaining the same...",
                    "What makes a thing what it is?",
                    "Parts replaced, but identity preserved?"
                ],
                'moderate': [
                    "A ship's planks are replaced one by one. Is it still the same ship?",
                    "Consider: if every part of something is replaced, what remains?",
                    "The Ship of Theseus paradox questions the nature of identity."
                ],
                'explicit': [
                    "The Ship of Theseus paradox: If all parts of a ship are replaced, is it the same ship?",
                    "Investigation available: Ship of Theseus - explore the nature of identity and continuity."
                ]
            },
            'trolley_problem': {
                'subtle': [
                    "A choice between two paths, both with consequences...",
                    "What is the right action when all options cause harm?",
                    "One life or many? The question weighs on you."
                ],
                'moderate': [
                    "A runaway trolley approaches a fork. Do you divert it?",
                    "Ethical dilemmas force us to choose between competing values.",
                    "The Trolley Problem challenges our moral intuitions."
                ],
                'explicit': [
                    "The Trolley Problem: A runaway trolley will kill five people unless you divert it to kill one. What do you do?",
                    "Investigation available: Trolley Problem - explore moral decision-making."
                ]
            }
        }
        
        # Get hints for this investigation
        investigation_hints = hint_templates.get(investigation_id, {})
        level_hints = investigation_hints.get(hint_level, [])
        
        if level_hints:
            # Use hint number to cycle through hints
            hint_index = (hint_number - 1) % len(level_hints)
            return level_hints[hint_index]
        
        # Generic hints if no specific ones
        generic_hints = {
            'subtle': [
                "Something philosophical lurks here...",
                "A deeper question awaits discovery.",
                "Look beyond the surface."
            ],
            'moderate': [
                "A philosophical investigation may be found in this area.",
                "Consider the deeper implications of what you observe.",
                "An investigation awaits those who look carefully."
            ],
            'explicit': [
                "A philosophical investigation is available here.",
                "You can discover an investigation by exploring this area."
            ]
        }
        
        generic = generic_hints.get(hint_level, generic_hints['moderate'])
        hint_index = (hint_number - 1) % len(generic)
        return generic[hint_index]
    
    async def suggest_investigations(
        self,
        session_id: UUID,
        region_id: Optional[str] = None,
        location_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Suggest investigations that might be discoverable based on context"""
        # Get all investigations that haven't been discovered
        discovered = await self.investigation_repo.get_investigations(session_id, completed=False)
        discovered_ids = {inv.investigation_id for inv in discovered}
        
        suggestions = []
        # This would integrate with investigation service to get available investigations
        # and provide hints for them
        
        return suggestions

