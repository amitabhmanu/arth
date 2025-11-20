from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.reasoning_service import ReasoningService
from app.services.llm_service import LLMService
from app.config import settings
from typing import Optional
from uuid import UUID

router = APIRouter(prefix="/reasoning", tags=["reasoning"])


class AnalyzeReasoningRequest(BaseModel):
    reasoning_text: str
    choice_id: Optional[str] = None
    choice_text: Optional[str] = None


def get_reasoning_service(db: AsyncSession = Depends(get_db)) -> ReasoningService:
    """Dependency to get reasoning service"""
    llm_service = LLMService(api_key=settings.openai_api_key)
    return ReasoningService(llm_service)


@router.post("/{session_id}/analyze")
async def analyze_reasoning(
    session_id: str,
    request: AnalyzeReasoningRequest,
    current_user: User = Depends(get_current_user),
    reasoning_service: ReasoningService = Depends(get_reasoning_service)
):
    """Analyze free-text reasoning"""
    try:
        response = await reasoning_service.analyze_reasoning(
            session_id=UUID(session_id),
            reasoning_text=request.reasoning_text,
            choice_id=request.choice_id,
            choice_text=request.choice_text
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
            detail=f"Failed to analyze reasoning: {str(e)}"
        )

