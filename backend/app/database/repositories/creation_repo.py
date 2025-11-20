from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_, func
from app.models.creation import Creation, CreationImpact
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class CreationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        creation_type: str,
        title: str,
        description: str,
        content: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Creation:
        """Create a new creation"""
        if content is None:
            content = {}
        if metadata is None:
            metadata = {}
        
        creation = Creation(
            id=uuid.uuid4(),
            session_id=session_id,
            creation_type=creation_type,
            title=title,
            description=description,
            content=content,
            creation_metadata=metadata,
            impact_score=0.0,
            released='draft',
            collaborators=[],
            contributions={},
            version='1.0',
            evolution_history=[],
            evolution_data={}
        )
        self.session.add(creation)
        await self.session.commit()
        await self.session.refresh(creation)
        return creation
    
    async def get_by_id(self, creation_id: uuid.UUID) -> Optional[Creation]:
        """Get a creation by ID"""
        result = await self.session.execute(
            select(Creation).where(Creation.id == creation_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID,
        creation_type: Optional[str] = None,
        released: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Creation]:
        """Get all creations for a session"""
        query = select(Creation).where(Creation.session_id == session_id)
        
        if creation_type:
            query = query.where(Creation.creation_type == creation_type)
        if released:
            query = query.where(Creation.released == released)
        
        query = query.order_by(desc(Creation.created_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update(
        self,
        creation_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[Creation]:
        """Update a creation"""
        creation = await self.get_by_id(creation_id)
        if not creation:
            return None
        
        for key, value in updates.items():
            if hasattr(creation, key):
                setattr(creation, key, value)
        
        await self.session.commit()
        await self.session.refresh(creation)
        return creation
    
    async def release(
        self,
        creation_id: uuid.UUID
    ) -> Optional[Creation]:
        """Release a creation to the world"""
        creation = await self.get_by_id(creation_id)
        if not creation:
            return None
        
        creation.released = 'released'
        creation.released_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(creation)
        return creation
    
    async def add_impact(
        self,
        creation_id: uuid.UUID,
        impact_type: str,
        impact_data: Dict[str, Any],
        npc_id: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> CreationImpact:
        """Add an impact record for a creation"""
        impact = CreationImpact(
            id=uuid.uuid4(),
            creation_id=creation_id,
            npc_id=npc_id,
            region_id=region_id,
            impact_type=impact_type,
            impact_data=impact_data
        )
        self.session.add(impact)
        await self.session.commit()
        await self.session.refresh(impact)
        return impact
    
    async def get_impacts(
        self,
        creation_id: uuid.UUID,
        limit: Optional[int] = None
    ) -> List[CreationImpact]:
        """Get all impacts for a creation"""
        query = select(CreationImpact).where(
            CreationImpact.creation_id == creation_id
        ).order_by(desc(CreationImpact.created_at))
        
        if limit:
            query = query.limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def calculate_impact_score(self, creation_id: uuid.UUID) -> float:
        """Calculate impact score based on all impacts"""
        impacts = await self.get_impacts(creation_id)
        if not impacts:
            return 0.0
        
        # Simple scoring: each impact type has a weight
        impact_weights = {
            'viewed': 1.0,
            'interpreted': 3.0,
            'modified': 5.0,
            'inspired': 8.0,
            'rejected': -2.0
        }
        
        score = 0.0
        for impact in impacts:
            weight = impact_weights.get(impact.impact_type, 1.0)
            score += weight
        
        # Normalize to 0-100 scale
        normalized_score = min(max(score / 10.0, 0.0), 100.0)
        
        # Update creation's impact score
        creation = await self.get_by_id(creation_id)
        if creation:
            creation.impact_score = normalized_score
            await self.session.commit()
        
        return normalized_score

