from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.legacy_repo import LegacyRepository
from app.database.repositories.creation_repo import CreationRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.legacy_service import LegacyService
from app.services.llm_service import LLMService
from app.config import settings
from typing import Optional, List, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/legacy", tags=["legacy"])


class TrackLegacyRequest(BaseModel):
    legacy_type: str  # 'creation', 'teaching', 'relationship', 'community_structure'
    title: str
    description: str
    source_id: Optional[str] = None
    source_type: Optional[str] = None
    impact_data: Optional[Dict[str, Any]] = None


class CalculateMutationRequest(BaseModel):
    time_passed_days: int = 30


@router.get("/{session_id}")
async def get_legacy(
    session_id: str,
    legacy_type: Optional[str] = None,
    min_persistence: Optional[float] = None,
    limit: Optional[int] = None,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all legacy items for a session"""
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
        
        legacy_repo = LegacyRepository(db)
        legacy_service = LegacyService(legacy_repo)
        
        legacy = await legacy_service.get_legacy(
            session_id=UUID(session_id),
            legacy_type=legacy_type,
            min_persistence=min_persistence,
            limit=limit,
            offset=offset
        )
        
        return legacy
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get legacy: {str(e)}"
        )


@router.get("/{session_id}/{legacy_id}")
async def get_legacy_item(
    session_id: str,
    legacy_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific legacy item"""
    try:
        # Validate UUIDs before processing
        try:
            session_uuid = UUID(session_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid session ID format: {session_id}"
            )
        
        try:
            legacy_uuid = UUID(legacy_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid legacy ID format: {legacy_id}"
            )
        
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(session_uuid)
        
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
        
        legacy_repo = LegacyRepository(db)
        legacy = await legacy_repo.get_by_id(legacy_uuid)
        
        if not legacy or legacy.session_id != session_uuid:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Legacy item not found"
            )
        
        return {
            "id": str(legacy.id),
            "legacy_type": legacy.legacy_type,
            "title": legacy.title,
            "description": legacy.description,
            "source_id": str(legacy.source_id) if legacy.source_id else None,
            "source_type": legacy.source_type,
            "persistence_score": legacy.persistence_score,
            "mutation_history": legacy.mutation_history,
            "impact_data": legacy.impact_data,
            "metadata": legacy.legacy_metadata,
            "created_at": legacy.created_at.isoformat() if legacy.created_at else None,
            "last_updated": legacy.last_updated.isoformat() if legacy.last_updated else None
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get legacy item: {str(e)}"
        )


@router.post("/{session_id}")
async def track_legacy(
    session_id: str,
    request: TrackLegacyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Track a new legacy item"""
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
        
        legacy_repo = LegacyRepository(db)
        creation_repo = CreationRepository(db) if request.source_type == "creation" else None
        legacy_service = LegacyService(legacy_repo, creation_repo)
        
        legacy = await legacy_service.track_legacy(
            session_id=UUID(session_id),
            legacy_type=request.legacy_type,
            title=request.title,
            description=request.description,
            source_id=UUID(request.source_id) if request.source_id else None,
            source_type=request.source_type,
            impact_data=request.impact_data
        )
        
        return legacy
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to track legacy: {str(e)}"
        )


@router.get("/{session_id}/impact")
async def get_legacy_impact(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get impact summary for all legacy items"""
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
        
        legacy_repo = LegacyRepository(db)
        summary = await legacy_repo.get_impact_summary(UUID(session_id))
        
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get legacy impact: {str(e)}"
        )


@router.post("/{session_id}/calculate")
async def recalculate_persistence(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Recalculate persistence scores for all legacy items"""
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
        
        legacy_repo = LegacyRepository(db)
        creation_repo = CreationRepository(db)
        legacy_service = LegacyService(legacy_repo, creation_repo)
        
        result = await legacy_service.recalculate_all_persistence(UUID(session_id))
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to recalculate persistence: {str(e)}"
        )


@router.post("/{session_id}/{legacy_id}/mutation")
async def calculate_mutation(
    session_id: str,
    legacy_id: str,
    request: CalculateMutationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Calculate how a legacy item has mutated over time"""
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
        
        legacy_repo = LegacyRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        legacy_service = LegacyService(legacy_repo, llm_service=llm_service)
        
        mutation = await legacy_service.calculate_mutation(
            legacy_id=UUID(legacy_id),
            time_passed_days=request.time_passed_days
        )
        
        return mutation
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate mutation: {str(e)}"
        )


@router.get("/{session_id}/{legacy_id}/impact")
async def measure_legacy_impact(
    session_id: str,
    legacy_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Measure the impact of a legacy item"""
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
        
        legacy_repo = LegacyRepository(db)
        legacy_service = LegacyService(legacy_repo)
        
        impact = await legacy_service.measure_impact(UUID(legacy_id))
        
        return impact
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to measure legacy impact: {str(e)}"
        )

