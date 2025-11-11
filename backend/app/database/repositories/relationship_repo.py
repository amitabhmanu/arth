from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.relationship import Relationship
from typing import Optional, List
import uuid


class RelationshipRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_mentor(
        self,
        session_id: uuid.UUID,
        mentor_id: str
    ) -> Optional[Relationship]:
        """Get relationship for a specific mentor"""
        result = await self.session.execute(
            select(Relationship).where(
                (Relationship.session_id == session_id) &
                (Relationship.mentor_id == mentor_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        session_id: uuid.UUID
    ) -> List[Relationship]:
        """Get all relationships for a session"""
        result = await self.session.execute(
            select(Relationship).where(
                Relationship.session_id == session_id
            )
        )
        return list(result.scalars().all())
    
    async def create(
        self,
        session_id: uuid.UUID,
        mentor_id: str,
        understanding_level: int = 0,
        trust_level: int = 0,
        impact_level: int = 0,
        relationship_level: int = 1,
        progression_history: Optional[list] = None
    ) -> Relationship:
        """Create a new relationship"""
        if progression_history is None:
            progression_history = []
        
        relationship = Relationship(
            id=uuid.uuid4(),
            session_id=session_id,
            mentor_id=mentor_id,
            understanding_level=understanding_level,
            trust_level=trust_level,
            impact_level=impact_level,
            relationship_level=relationship_level,
            progression_history=progression_history
        )
        self.session.add(relationship)
        await self.session.commit()
        await self.session.refresh(relationship)
        return relationship
    
    async def update(
        self,
        relationship_id: uuid.UUID,
        updates: dict
    ) -> Optional[Relationship]:
        """Update relationship"""
        result = await self.session.execute(
            select(Relationship).where(Relationship.id == relationship_id)
        )
        relationship = result.scalar_one_or_none()
        
        if not relationship:
            return None
        
        for key, value in updates.items():
            if hasattr(relationship, key):
                setattr(relationship, key, value)
        
        await self.session.commit()
        await self.session.refresh(relationship)
        return relationship

