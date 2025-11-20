from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.synthesis_service import SynthesisService
from app.services.llm_service import LLMService
from app.database.repositories.synthesis_repo import SynthesisRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from app.config import settings
from typing import Optional
from uuid import UUID
import traceback

router = APIRouter(prefix="/synthesis", tags=["synthesis"])


class ResolveCrisisRequest(BaseModel):
    choice: str
    reasoning: str
    synthesis_approach: str


def get_synthesis_service(db: AsyncSession = Depends(get_db)) -> SynthesisService:
    """Dependency to get synthesis service"""
    llm_service = LLMService(api_key=settings.openai_api_key)
    synthesis_repo = SynthesisRepository(db)
    relationship_repo = RelationshipRepository(db)
    return SynthesisService(synthesis_repo, relationship_repo, llm_service)


@router.get("/{session_id}/crises")
async def get_crises(
    session_id: str,
    resolved: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_user),
    synthesis_service: SynthesisService = Depends(get_synthesis_service)
):
    """Get synthesis crises for a session"""
    try:
        response = await synthesis_service.get_crises(
            session_id=UUID(session_id),
            resolved=resolved
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        error_detail = f"Failed to get crises: {str(e)}\n{traceback.format_exc()}"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )


@router.post("/{session_id}/check-trigger")
async def check_crisis_trigger(
    session_id: str,
    current_user: User = Depends(get_current_user),
    synthesis_service: SynthesisService = Depends(get_synthesis_service)
):
    """Check if a synthesis crisis should be triggered"""
    try:
        response = await synthesis_service.check_crisis_trigger(
            session_id=UUID(session_id)
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check trigger: {str(e)}"
        )


@router.post("/{session_id}/check-paradox-trigger")
async def check_paradox_crisis_trigger(
    session_id: str,
    investigation_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    synthesis_service: SynthesisService = Depends(get_synthesis_service)
):
    """Check if a paradox-based synthesis crisis should be triggered"""
    try:
        response = await synthesis_service.check_paradox_crisis_trigger(
            session_id=UUID(session_id),
            investigation_id=investigation_id
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check paradox trigger: {str(e)}"
        )


@router.post("/{session_id}/crises/{crisis_id}/resolve")
async def resolve_crisis(
    session_id: str,
    crisis_id: str,
    request: ResolveCrisisRequest,
    current_user: User = Depends(get_current_user),
    synthesis_service: SynthesisService = Depends(get_synthesis_service)
):
    """Resolve a synthesis crisis"""
    try:
        response = await synthesis_service.resolve_crisis(
            session_id=UUID(session_id),
            crisis_id=UUID(crisis_id),
            choice=request.choice,
            reasoning=request.reasoning,
            synthesis_approach=request.synthesis_approach
        )
        if not response.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=response.get("error", "Failed to resolve crisis")
            )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to resolve crisis: {str(e)}"
        )

