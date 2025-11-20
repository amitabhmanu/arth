from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.relationship_repo import RelationshipRepository
from app.services.investigation_service import InvestigationService
from app.services.journal_service import JournalService
from app.services.llm_service import LLMService
from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
from app.database.repositories.investigation_discovery_repo import InvestigationDiscoveryRepository
from app.database.repositories.investigation_repo import InvestigationRepository
from app.services.investigation_discovery_service import InvestigationDiscoveryService
from app.config import settings
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel

router = APIRouter(prefix="/investigations", tags=["investigations"])


class DiscoverInvestigationRequest(BaseModel):
    investigation_id: str


class ProgressInvestigationRequest(BaseModel):
    stage: int
    player_response: Optional[str] = None
    mentor_perspectives_viewed: Optional[List[str]] = None


class GenerateHintRequest(BaseModel):
    investigation_id: str
    hint_level: Optional[str] = 'moderate'  # 'subtle', 'moderate', 'explicit'


@router.get("/{session_id}/available")
async def get_available_investigations(
    session_id: str,
    region: Optional[str] = None,
    observations: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of investigations available for discovery"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        observations_list = observations.split(",") if observations else None
        
        available = await investigation_service.get_available_investigations(
            UUID(session_id),
            region=region,
            observations=observations_list
        )
        
        return {
            "available_investigations": available
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting available investigations: {str(e)}"
        )


@router.get("/{session_id}/discovered")
async def get_discovered_investigations(
    session_id: str,
    completed: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of player's discovered investigations"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        discovered = await investigation_service.get_discovered_investigations(
            UUID(session_id),
            completed=completed
        )
        
        return {
            "discovered_investigations": discovered
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting discovered investigations: {str(e)}"
        )


@router.post("/{session_id}/discover")
async def discover_investigation(
    session_id: str,
    request: DiscoverInvestigationRequest,
    region_id: Optional[str] = None,
    location_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Discover an investigation"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        # Build discovery context
        discovery_context = {
            "region_id": region_id,
            "location_id": location_id,
            "discovered_via": "manual"  # or 'hint', 'observation', etc.
        }
        
        investigation = await investigation_service.discover_investigation(
            UUID(session_id),
            request.investigation_id,
            discovery_context=discovery_context
        )
        
        if not investigation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Investigation '{request.investigation_id}' not found"
            )
        
        return {
            "investigation": investigation,
            "message": "Investigation discovered"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error discovering investigation: {str(e)}"
        )


@router.get("/{session_id}/{investigation_id}")
async def get_investigation(
    session_id: str,
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get investigation details"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        investigation = await investigation_service.get_investigation(
            UUID(session_id),
            investigation_id
        )
        
        if not investigation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Investigation '{investigation_id}' not found for this session"
            )
        
        return {
            "investigation": investigation
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting investigation: {str(e)}"
        )


@router.post("/{session_id}/{investigation_id}/progress")
async def progress_investigation(
    session_id: str,
    investigation_id: str,
    request: ProgressInvestigationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Advance investigation to next stage"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        investigation = await investigation_service.progress_investigation(
            UUID(session_id),
            investigation_id,
            request.stage,
            player_response=request.player_response,
            mentor_perspectives_viewed=request.mentor_perspectives_viewed
        )
        
        if not investigation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Investigation '{investigation_id}' not found or invalid stage"
            )
        
        return {
            "investigation": investigation,
            "message": "Investigation progressed"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error progressing investigation: {str(e)}"
        )


@router.get("/{session_id}/{investigation_id}/mentor-perspectives")
async def get_mentor_perspectives(
    session_id: str,
    investigation_id: str,
    stage: int,
    mentor_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get mentor perspectives on an investigation stage"""
    try:
        relationship_repo = RelationshipRepository(db)
        # Initialize journal service for investigation journal entries
        journal_repo = JournalRepository(db)
        reflection_prompt_repo = ReflectionPromptRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
        investigation_service = InvestigationService(db, relationship_repo, journal_service)
        
        perspectives = await investigation_service.get_mentor_perspectives(
            investigation_id,
            stage,
            mentor_id=mentor_id
        )
        
        return {
            "perspectives": perspectives
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting mentor perspectives: {str(e)}"
        )


@router.post("/{session_id}/hint")
async def generate_hint(
    session_id: str,
    request: GenerateHintRequest,
    region_id: Optional[str] = None,
    location_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a hint for discovering an investigation"""
    try:
        discovery_repo = InvestigationDiscoveryRepository(db)
        investigation_repo = InvestigationRepository(db)
        discovery_service = InvestigationDiscoveryService(discovery_repo, investigation_repo)
        
        context = {
            "region_id": region_id,
            "location_id": location_id
        }
        
        hint = await discovery_service.generate_hint(
            UUID(session_id),
            request.investigation_id,
            request.hint_level or 'moderate',
            context
        )
        
        return hint
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating hint: {str(e)}"
        )


@router.get("/{session_id}/{investigation_id}/discovery-history")
async def get_discovery_history(
    session_id: str,
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get discovery history for an investigation"""
    try:
        discovery_repo = InvestigationDiscoveryRepository(db)
        investigation_repo = InvestigationRepository(db)
        discovery_service = InvestigationDiscoveryService(discovery_repo, investigation_repo)
        
        history = await discovery_service.get_discovery_history(
            UUID(session_id),
            investigation_id
        )
        
        return history
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting discovery history: {str(e)}"
        )


@router.post("/{session_id}/discovery-attempt")
async def record_discovery_attempt(
    session_id: str,
    investigation_id: str,
    region_id: Optional[str] = None,
    location_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Record a discovery attempt"""
    try:
        discovery_repo = InvestigationDiscoveryRepository(db)
        investigation_repo = InvestigationRepository(db)
        discovery_service = InvestigationDiscoveryService(discovery_repo, investigation_repo)
        
        attempt_context = {
            "region_id": region_id,
            "location_id": location_id
        }
        
        result = await discovery_service.record_discovery_attempt(
            UUID(session_id),
            investigation_id,
            attempt_context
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
            detail=f"Error recording discovery attempt: {str(e)}"
        )

