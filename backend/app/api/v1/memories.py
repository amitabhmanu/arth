from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.memory_repo import MemoryRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.memory_service import MemoryService
from typing import Optional, List, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/memories", tags=["memories"])


class CreateMemoryRequest(BaseModel):
    title: str
    description: str
    memory_type: str  # 'dialogue', 'location', 'event', 'reflection', 'achievement', 'creation'
    source_id: Optional[str] = None
    source_type: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    significance_score: str = 'normal'  # 'low', 'normal', 'high', 'profound'


class UpdateMemoryRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    significance_score: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@router.post("/{session_id}")
async def create_memory(
    session_id: str,
    request: CreateMemoryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new memory"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        memory = await memory_service.create_memory(
            session_id=UUID(session_id),
            title=request.title,
            description=request.description,
            memory_type=request.memory_type,
            source_id=request.source_id,
            source_type=request.source_type,
            context=request.context,
            metadata=request.metadata,
            significance_score=request.significance_score
        )
        
        return memory
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create memory: {str(e)}"
        )


@router.get("/{session_id}")
async def get_memories(
    session_id: str,
    memory_type: Optional[str] = None,
    source_type: Optional[str] = None,
    significance_score: Optional[str] = None,
    limit: Optional[int] = None,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all memories for a session"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        result = await memory_service.get_memories(
            session_id=UUID(session_id),
            memory_type=memory_type,
            source_type=source_type,
            significance_score=significance_score,
            limit=limit,
            offset=offset
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get memories: {str(e)}"
        )


@router.get("/{session_id}/{memory_id}")
async def get_memory(
    session_id: str,
    memory_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a single memory by ID"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        memory = await memory_service.get_memory(UUID(memory_id))
        
        if not memory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Memory not found"
            )
        
        return memory
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get memory: {str(e)}"
        )


@router.put("/{session_id}/{memory_id}")
async def update_memory(
    session_id: str,
    memory_id: str,
    request: UpdateMemoryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a memory"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        updates = {}
        if request.title is not None:
            updates["title"] = request.title
        if request.description is not None:
            updates["description"] = request.description
        if request.significance_score is not None:
            updates["significance_score"] = request.significance_score
        if request.metadata is not None:
            updates["memory_metadata"] = request.metadata
        
        updated = await memory_service.update_memory(UUID(memory_id), updates)
        
        return updated
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update memory: {str(e)}"
        )


@router.delete("/{session_id}/{memory_id}")
async def delete_memory(
    session_id: str,
    memory_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a memory"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        result = await memory_service.delete_memory(UUID(memory_id))
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete memory: {str(e)}"
        )


@router.get("/{session_id}/stats")
async def get_memory_stats(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get memory statistics for a session"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        memory_repo = MemoryRepository(db)
        memory_service = MemoryService(memory_repo)
        
        stats = await memory_service.get_memory_stats(UUID(session_id))
        
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get memory stats: {str(e)}"
        )

