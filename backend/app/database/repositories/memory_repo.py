from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.models.memory import Memory
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class MemoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        title: str,
        description: str,
        memory_type: str,
        source_id: Optional[str] = None,
        source_type: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        significance_score: str = 'normal'
    ) -> Memory:
        """Create a new memory"""
        if context is None:
            context = {}
        if metadata is None:
            metadata = {}
        
        memory = Memory(
            id=uuid.uuid4(),
            session_id=session_id,
            title=title,
            description=description,
            memory_type=memory_type,
            source_id=source_id,
            source_type=source_type,
            context=context,
            memory_metadata=metadata,
            significance_score=significance_score
        )
        self.session.add(memory)
        await self.session.commit()
        await self.session.refresh(memory)
        return memory
    
    async def get_by_id(self, memory_id: uuid.UUID) -> Optional[Memory]:
        """Get a memory by ID"""
        result = await self.session.execute(
            select(Memory).where(Memory.id == memory_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID,
        memory_type: Optional[str] = None,
        source_type: Optional[str] = None,
        significance_score: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Memory]:
        """Get all memories for a session with optional filters"""
        query = select(Memory).where(Memory.session_id == session_id)
        
        if memory_type:
            query = query.where(Memory.memory_type == memory_type)
        if source_type:
            query = query.where(Memory.source_type == source_type)
        if significance_score:
            query = query.where(Memory.significance_score == significance_score)
        
        query = query.order_by(desc(Memory.created_at))
        
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update(
        self,
        memory_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[Memory]:
        """Update a memory"""
        memory = await self.get_by_id(memory_id)
        if not memory:
            return None
        
        for key, value in updates.items():
            if hasattr(memory, key):
                setattr(memory, key, value)
        
        await self.session.commit()
        await self.session.refresh(memory)
        return memory
    
    async def delete(self, memory_id: uuid.UUID) -> bool:
        """Delete a memory"""
        memory = await self.get_by_id(memory_id)
        if not memory:
            return False
        
        await self.session.delete(memory)
        await self.session.commit()
        return True
    
    async def count_by_session(
        self,
        session_id: uuid.UUID,
        memory_type: Optional[str] = None
    ) -> int:
        """Count memories for a session"""
        query = select(func.count(Memory.id)).where(Memory.session_id == session_id)
        
        if memory_type:
            query = query.where(Memory.memory_type == memory_type)
        
        result = await self.session.execute(query)
        return result.scalar() or 0

