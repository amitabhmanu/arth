from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.insight_service import InsightService
from app.services.llm_service import LLMService
from app.database.repositories.insight_repo import InsightRepository
from app.database.repositories.choice_repo import ChoiceRepository
from app.config import settings
from typing import Optional, List
from uuid import UUID

router = APIRouter(prefix="/insights", tags=["insights"])


class GenerateInsightsRequest(BaseModel):
    insight_types: Optional[List[str]] = None


def get_insight_service(db: AsyncSession = Depends(get_db)) -> InsightService:
    """Dependency to get insight service"""
    llm_service = LLMService(api_key=settings.openai_api_key)
    insight_repo = InsightRepository(db)
    choice_repo = ChoiceRepository(db)
    return InsightService(insight_repo, choice_repo, llm_service)


@router.get("/{session_id}")
async def get_insights(
    session_id: str,
    insight_type: Optional[str] = Query(None),
    viewed: Optional[bool] = Query(None),
    limit: Optional[int] = Query(None),
    offset: int = Query(0),
    current_user: User = Depends(get_current_user),
    insight_service: InsightService = Depends(get_insight_service)
):
    """Get insights for a session"""
    try:
        response = await insight_service.get_insights(
            session_id=UUID(session_id),
            insight_type=insight_type,
            viewed=viewed,
            limit=limit,
            offset=offset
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
            detail=f"Failed to get insights: {str(e)}"
        )


@router.post("/{session_id}/generate")
async def generate_insights(
    session_id: str,
    request: GenerateInsightsRequest,
    current_user: User = Depends(get_current_user),
    insight_service: InsightService = Depends(get_insight_service)
):
    """Generate insights for a session"""
    try:
        response = await insight_service.generate_insights(
            session_id=UUID(session_id),
            insight_types=request.insight_types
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
            detail=f"Failed to generate insights: {str(e)}"
        )


@router.post("/{session_id}/{insight_id}/view")
async def mark_insight_viewed(
    session_id: str,
    insight_id: str,
    current_user: User = Depends(get_current_user),
    insight_service: InsightService = Depends(get_insight_service)
):
    """Mark an insight as viewed"""
    try:
        response = await insight_service.mark_insight_viewed(
            session_id=UUID(session_id),
            insight_id=UUID(insight_id)
        )
        if not response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Insight not found"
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
            detail=f"Failed to mark insight viewed: {str(e)}"
        )

