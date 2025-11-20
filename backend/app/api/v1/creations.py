from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.creation_repo import CreationRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.creation_service import CreationService
from app.services.llm_service import LLMService
from app.config import settings
from typing import Optional, List, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/creations", tags=["creations"])


class CreateCreationRequest(BaseModel):
    creation_type: str  # 'art', 'writing', 'structure', 'teaching', 'garden', 'music'
    title: str
    description: str
    content: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class UpdateCreationRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


@router.post("/{session_id}")
async def create_creation(
    session_id: str,
    request: CreateCreationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new creation"""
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
        
        creation_repo = CreationRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        creation_service = CreationService(creation_repo, llm_service)
        
        creation = await creation_service.create_creation(
            session_id=UUID(session_id),
            creation_type=request.creation_type,
            title=request.title,
            description=request.description,
            content=request.content,
            metadata=request.metadata
        )
        
        return creation
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create creation: {str(e)}"
        )


@router.get("/{session_id}")
async def get_creations(
    session_id: str,
    type_filter: Optional[str] = None,
    released: Optional[str] = None,
    limit: Optional[int] = None,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all creations for a session"""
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
        
        creation_repo = CreationRepository(db)
        creation_service = CreationService(creation_repo)
        
        creations = await creation_service.get_creations(
            session_id=UUID(session_id),
            type_filter=type_filter,
            released=released,
            limit=limit,
            offset=offset
        )
        
        return creations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get creations: {str(e)}"
        )


@router.get("/{session_id}/{creation_id}")
async def get_creation(
    session_id: str,
    creation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific creation"""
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
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        return {
            "id": str(creation.id),
            "creation_type": creation.creation_type,
            "title": creation.title,
            "description": creation.description,
            "content": creation.content,
            "metadata": creation.creation_metadata,
            "impact_score": creation.impact_score,
            "released": creation.released,
            "released_at": creation.released_at.isoformat() if creation.released_at else None,
            "created_at": creation.created_at.isoformat() if creation.created_at else None
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get creation: {str(e)}"
        )


@router.put("/{session_id}/{creation_id}")
async def update_creation(
    session_id: str,
    creation_id: str,
    request: UpdateCreationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a creation"""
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
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        updates = {}
        if request.title is not None:
            updates["title"] = request.title
        if request.description is not None:
            updates["description"] = request.description
        if request.content is not None:
            updates["content"] = request.content
        if request.metadata is not None:
            updates["creation_metadata"] = request.metadata
        
        creation_service = CreationService(creation_repo)
        updated = await creation_service.update_creation(UUID(creation_id), updates)
        
        return updated
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update creation: {str(e)}"
        )


@router.post("/{session_id}/{creation_id}/release")
async def release_creation(
    session_id: str,
    creation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Release a creation to the world"""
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
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        creation_service = CreationService(creation_repo)
        result = await creation_service.release_creation(UUID(creation_id))
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to release creation: {str(e)}"
        )


@router.post("/{session_id}/{creation_id}/collaborator")
async def add_collaborator(
    session_id: str,
    creation_id: str,
    collaborator_id: str,
    collaborator_type: str = "mentor",
    contribution_description: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add a collaborator to a creation"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session or session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        creation_service = CreationService(creation_repo)
        result = await creation_service.add_collaborator(
            UUID(creation_id),
            collaborator_id,
            collaborator_type,
            contribution_description
        )
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add collaborator: {str(e)}"
        )


@router.post("/{session_id}/{creation_id}/evolve")
async def evolve_creation(
    session_id: str,
    creation_id: str,
    evolution_description: str,
    evolution_type: str = "minor",
    evolved_by: Optional[str] = None,
    changes: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Evolve a creation to a new version"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session or session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        creation_service = CreationService(creation_repo)
        result = await creation_service.evolve_creation(
            UUID(creation_id),
            evolution_description,
            evolution_type,
            evolved_by,
            changes
        )
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to evolve creation: {str(e)}"
        )


@router.post("/{session_id}/{creation_id}/collaborative-evolve")
async def collaborative_evolve(
    session_id: str,
    creation_id: str,
    collaborator_id: str,
    contribution: str,
    changes: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Evolve a creation through collaboration"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session or session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        creation_service = CreationService(creation_repo)
        result = await creation_service.collaborative_evolve(
            UUID(creation_id),
            collaborator_id,
            contribution,
            changes
        )
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to collaboratively evolve creation: {str(e)}"
        )


@router.get("/{session_id}/{creation_id}/evolution")
async def get_evolution_history(
    session_id: str,
    creation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the evolution history of a creation"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session or session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        creation_repo = CreationRepository(db)
        creation = await creation_repo.get_by_id(UUID(creation_id))
        
        if not creation or creation.session_id != UUID(session_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Creation not found"
            )
        
        creation_service = CreationService(creation_repo)
        result = await creation_service.get_evolution_history(UUID(creation_id))
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get evolution history: {str(e)}"
        )


@router.get("/{session_id}/{creation_id}/impact")
async def get_creation_impact(
    session_id: str,
    creation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get impact analysis for a creation"""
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
        
        creation_repo = CreationRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        creation_service = CreationService(creation_repo, llm_service)
        
        impact = await creation_service.calculate_impact(UUID(creation_id))
        
        return impact
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get creation impact: {str(e)}"
        )

