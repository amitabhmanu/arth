from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_, func
from app.models.legacy import Legacy
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class LegacyRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        legacy_type: str,
        title: str,
        description: str,
        source_id: Optional[uuid.UUID] = None,
        source_type: Optional[str] = None,
        persistence_score: float = 0.0,
        mutation_history: Optional[List[Dict[str, Any]]] = None,
        impact_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Legacy:
        """Create a new legacy item"""
        if mutation_history is None:
            mutation_history = []
        if impact_data is None:
            impact_data = {}
        if metadata is None:
            metadata = {}
        
        legacy = Legacy(
            id=uuid.uuid4(),
            session_id=session_id,
            legacy_type=legacy_type,
            title=title,
            description=description,
            source_id=source_id,
            source_type=source_type,
            persistence_score=persistence_score,
            mutation_history=mutation_history,
            impact_data=impact_data,
            legacy_metadata=metadata
        )
        self.session.add(legacy)
        await self.session.commit()
        await self.session.refresh(legacy)
        return legacy
    
    async def get_by_id(self, legacy_id: uuid.UUID) -> Optional[Legacy]:
        """Get a legacy item by ID"""
        result = await self.session.execute(
            select(Legacy).where(Legacy.id == legacy_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID,
        legacy_type: Optional[str] = None,
        min_persistence: Optional[float] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Legacy]:
        """Get all legacy items for a session"""
        query = select(Legacy).where(Legacy.session_id == session_id)
        
        if legacy_type:
            query = query.where(Legacy.legacy_type == legacy_type)
        if min_persistence is not None:
            query = query.where(Legacy.persistence_score >= min_persistence)
        
        query = query.order_by(desc(Legacy.persistence_score), desc(Legacy.created_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update(
        self,
        legacy_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[Legacy]:
        """Update a legacy item"""
        legacy = await self.get_by_id(legacy_id)
        if not legacy:
            return None
        
        for key, value in updates.items():
            if hasattr(legacy, key):
                setattr(legacy, key, value)
        
        legacy.last_updated = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(legacy)
        return legacy
    
    async def add_mutation(
        self,
        legacy_id: uuid.UUID,
        mutation_data: Dict[str, Any]
    ) -> Optional[Legacy]:
        """Add a mutation to the mutation history"""
        legacy = await self.get_by_id(legacy_id)
        if not legacy:
            return None
        
        mutation_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "mutation": mutation_data
        }
        
        if not legacy.mutation_history:
            legacy.mutation_history = []
        
        legacy.mutation_history.append(mutation_entry)
        legacy.last_updated = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(legacy)
        return legacy
    
    async def update_persistence_score(
        self,
        legacy_id: uuid.UUID,
        persistence_score: float
    ) -> Optional[Legacy]:
        """Update the persistence score for a legacy item"""
        legacy = await self.get_by_id(legacy_id)
        if not legacy:
            return None
        
        legacy.persistence_score = max(0.0, min(1.0, persistence_score))
        legacy.last_updated = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(legacy)
        return legacy
    
    async def get_impact_summary(
        self,
        session_id: uuid.UUID
    ) -> Dict[str, Any]:
        """Get a summary of all legacy impacts"""
        legacies = await self.get_all_by_session(session_id)
        
        total_legacy_items = len(legacies)
        total_impact_score = sum(l.persistence_score for l in legacies)
        average_persistence = total_impact_score / total_legacy_items if total_legacy_items > 0 else 0.0
        
        legacy_by_type = {}
        for legacy in legacies:
            if legacy.legacy_type not in legacy_by_type:
                legacy_by_type[legacy.legacy_type] = []
            legacy_by_type[legacy.legacy_type].append({
                "id": str(legacy.id),
                "title": legacy.title,
                "persistence_score": legacy.persistence_score
            })
        
        return {
            "total_legacy_items": total_legacy_items,
            "average_persistence": average_persistence,
            "legacy_by_type": legacy_by_type,
            "high_persistence_items": [
                {
                    "id": str(l.id),
                    "title": l.title,
                    "persistence_score": l.persistence_score
                }
                for l in legacies if l.persistence_score >= 0.7
            ]
        }

