from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.relationship_repo import RelationshipRepository
from app.models.relationship import Relationship
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone


class RelationshipService:
    def __init__(self, session: AsyncSession):
        self.relationship_repo = RelationshipRepository(session)
    
    async def get_relationship(
        self,
        session_id: UUID,
        mentor_id: str
    ) -> Optional[Relationship]:
        """Get relationship for a specific mentor"""
        return await self.relationship_repo.get_by_mentor(session_id, mentor_id)
    
    async def get_all_relationships(
        self,
        session_id: UUID
    ) -> List[Relationship]:
        """Get all relationships for a session"""
        return await self.relationship_repo.get_all(session_id)
    
    async def update_relationship(
        self,
        session_id: UUID,
        mentor_id: str,
        understanding_delta: int,
        trust_delta: int,
        impact_delta: int,
        trigger: str
    ) -> Relationship:
        """Update relationship after a dialogue exchange or choice"""
        # Validate delta ranges (-50 to +50)
        if not (-50 <= understanding_delta <= 50):
            raise ValueError("understanding_delta must be between -50 and 50")
        if not (-50 <= trust_delta <= 50):
            raise ValueError("trust_delta must be between -50 and 50")
        if not (-50 <= impact_delta <= 50):
            raise ValueError("impact_delta must be between -50 and 50")
        
        # Get or create relationship
        relationship = await self.relationship_repo.get_by_mentor(session_id, mentor_id)
        
        if not relationship:
            relationship = await self.relationship_repo.create(
                session_id=session_id,
                mentor_id=mentor_id,
                understanding_level=0,
                trust_level=0,
                impact_level=0,
                relationship_level=1,
                progression_history=[{
                    "level": 1,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "trigger": "initial_meeting"
                }]
            )
        
        # Calculate new values (clamp to 0-100)
        new_understanding = max(0, min(100, relationship.understanding_level + understanding_delta))
        new_trust = max(0, min(100, relationship.trust_level + trust_delta))
        new_impact = max(0, min(100, relationship.impact_level + impact_delta))
        
        # Calculate new relationship level
        avg = (new_understanding + new_trust + new_impact) / 3
        new_level = self._calculate_level(avg)
        level_changed = new_level != relationship.relationship_level
        
        # Update progression history if level changed
        progression_history = list(relationship.progression_history) if relationship.progression_history else []
        if level_changed:
            progression_history.append({
                "level": new_level,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "trigger": trigger
            })
        
        # Update relationship
        updated = await self.relationship_repo.update(
            relationship.id,
            {
                "understanding_level": new_understanding,
                "trust_level": new_trust,
                "impact_level": new_impact,
                "relationship_level": new_level,
                "progression_history": progression_history
            }
        )
        
        return updated
    
    def _calculate_level(self, average: float) -> int:
        """Calculate relationship level based on average of understanding, trust, and impact"""
        if average >= 76:
            return 4
        elif average >= 51:
            return 3
        elif average >= 26:
            return 2
        else:
            return 1

