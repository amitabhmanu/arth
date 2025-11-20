from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.pattern_analysis_service import PatternAnalysisService
from app.database.repositories.pattern_analysis_repo import PatternAnalysisRepository
from app.database.repositories.choice_repo import ChoiceRepository
from typing import Optional
from uuid import UUID

router = APIRouter(prefix="/patterns", tags=["patterns"])


class AnalyzePatternsRequest(BaseModel):
    pattern_type: str = "philosophical"


def get_pattern_service(db: AsyncSession = Depends(get_db)) -> PatternAnalysisService:
    """Dependency to get pattern analysis service"""
    pattern_repo = PatternAnalysisRepository(db)
    choice_repo = ChoiceRepository(db)
    return PatternAnalysisService(pattern_repo, choice_repo)


@router.get("/{session_id}")
async def get_patterns(
    session_id: str,
    pattern_type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    pattern_service: PatternAnalysisService = Depends(get_pattern_service)
):
    """Get pattern analyses for a session"""
    try:
        response = await pattern_service.get_patterns(
            session_id=UUID(session_id),
            pattern_type=pattern_type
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
            detail=f"Failed to get patterns: {str(e)}"
        )


@router.post("/{session_id}/analyze")
async def analyze_patterns(
    session_id: str,
    request: AnalyzePatternsRequest,
    current_user: User = Depends(get_current_user),
    pattern_service: PatternAnalysisService = Depends(get_pattern_service)
):
    """Analyze patterns for a session"""
    try:
        response = await pattern_service.analyze_patterns(
            session_id=UUID(session_id),
            pattern_type=request.pattern_type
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
            detail=f"Failed to analyze patterns: {str(e)}"
        )

