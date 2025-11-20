from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.memory_repo import MemoryRepository
from uuid import UUID
from datetime import datetime


class MemoryService:
    def __init__(self, memory_repo: MemoryRepository):
        self.memory_repo = memory_repo
    
    async def create_memory(
        self,
        session_id: UUID,
        title: str,
        description: str,
        memory_type: str,
        source_id: Optional[str] = None,
        source_type: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        significance_score: str = 'normal'
    ) -> Dict[str, Any]:
        """Create a new memory"""
        # Validate memory type
        valid_types = ['dialogue', 'location', 'event', 'reflection', 'achievement', 'creation']
        if memory_type not in valid_types:
            raise ValueError(f"Invalid memory type. Must be one of: {valid_types}")
        
        # Validate significance score
        valid_scores = ['low', 'normal', 'high', 'profound']
        if significance_score not in valid_scores:
            raise ValueError(f"Invalid significance score. Must be one of: {valid_scores}")
        
        # Add timestamp to context if not present
        if context is None:
            context = {}
        if 'created_at' not in context:
            context['created_at'] = datetime.now().isoformat()
        
        memory = await self.memory_repo.create(
            session_id=session_id,
            title=title,
            description=description,
            memory_type=memory_type,
            source_id=source_id,
            source_type=source_type,
            context=context,
            metadata=metadata or {},
            significance_score=significance_score
        )
        
        return {
            "id": str(memory.id),
            "title": memory.title,
            "description": memory.description,
            "memory_type": memory.memory_type,
            "source_id": memory.source_id,
            "source_type": memory.source_type,
            "context": memory.context,
            "metadata": memory.memory_metadata,
            "significance_score": memory.significance_score,
            "created_at": memory.created_at.isoformat() if memory.created_at else None
        }
    
    async def get_memories(
        self,
        session_id: UUID,
        memory_type: Optional[str] = None,
        source_type: Optional[str] = None,
        significance_score: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get all memories for a session"""
        memories = await self.memory_repo.get_all_by_session(
            session_id=session_id,
            memory_type=memory_type,
            source_type=source_type,
            significance_score=significance_score,
            limit=limit,
            offset=offset
        )
        
        return {
            "memories": [
                {
                    "id": str(m.id),
                    "title": m.title,
                    "description": m.description,
                    "memory_type": m.memory_type,
                    "source_id": m.source_id,
                    "source_type": m.source_type,
                    "context": m.context,
                    "metadata": m.memory_metadata,
                    "significance_score": m.significance_score,
                    "created_at": m.created_at.isoformat() if m.created_at else None
                }
                for m in memories
            ],
            "total": len(memories)
        }
    
    async def get_memory(self, memory_id: UUID) -> Optional[Dict[str, Any]]:
        """Get a single memory by ID"""
        memory = await self.memory_repo.get_by_id(memory_id)
        if not memory:
            return None
        
        return {
            "id": str(memory.id),
            "title": memory.title,
            "description": memory.description,
            "memory_type": memory.memory_type,
            "source_id": memory.source_id,
            "source_type": memory.source_type,
            "context": memory.context,
            "metadata": memory.memory_metadata,
            "significance_score": memory.significance_score,
            "created_at": memory.created_at.isoformat() if memory.created_at else None,
            "updated_at": memory.updated_at.isoformat() if memory.updated_at else None
        }
    
    async def update_memory(
        self,
        memory_id: UUID,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a memory"""
        memory = await self.memory_repo.update(memory_id, updates)
        if not memory:
            raise ValueError("Memory not found")
        
        return {
            "id": str(memory.id),
            "title": memory.title,
            "description": memory.description,
            "memory_type": memory.memory_type,
            "source_id": memory.source_id,
            "source_type": memory.source_type,
            "context": memory.context,
            "metadata": memory.memory_metadata,
            "significance_score": memory.significance_score,
            "updated_at": memory.updated_at.isoformat() if memory.updated_at else None
        }
    
    async def delete_memory(self, memory_id: UUID) -> Dict[str, Any]:
        """Delete a memory"""
        success = await self.memory_repo.delete(memory_id)
        if not success:
            raise ValueError("Memory not found")
        
        return {
            "success": True,
            "message": "Memory deleted successfully"
        }
    
    async def get_memory_stats(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Get statistics about memories for a session"""
        total = await self.memory_repo.count_by_session(session_id)
        
        # Count by type
        type_counts = {}
        for memory_type in ['dialogue', 'location', 'event', 'reflection', 'achievement', 'creation']:
            count = await self.memory_repo.count_by_session(session_id, memory_type)
            if count > 0:
                type_counts[memory_type] = count
        
        # Count by significance
        significance_counts = {}
        for score in ['low', 'normal', 'high', 'profound']:
            memories = await self.memory_repo.get_all_by_session(
                session_id=session_id,
                significance_score=score
            )
            count = len(memories)
            if count > 0:
                significance_counts[score] = count
        
        return {
            "total_memories": total,
            "by_type": type_counts,
            "by_significance": significance_counts
        }

