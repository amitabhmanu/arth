from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.profile_service import ProfileService
from app.services.session_service import SessionService
from typing import Optional, Dict, List
from uuid import UUID

router = APIRouter(prefix="/profile", tags=["profile"])


class AnalyzeChoiceRequest(BaseModel):
    choice_id: Optional[str] = None
    choice_text: str = Field(..., min_length=1, max_length=500)
    choice_type: str = Field(..., pattern="^(guided|free_text)$")
    context: str
    mentor_id: str


class ProfileResponse(BaseModel):
    id: str
    session_id: str
    alignment_scores: Dict[str, int]
    choice_patterns: List[dict]
    dominant_traditions: List[dict]
    created_at: str
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class AnalyzeChoiceResponse(BaseModel):
    impact: dict
    updated_profile: dict


async def verify_session_ownership(
    session_id: str,
    user: User,
    db: AsyncSession
) -> bool:
    """Verify that the session belongs to the user"""
    session_service = SessionService(db)
    session = await session_service.get_session(session_id, user)
    return session is not None


@router.get("/{session_id}", response_model=ProfileResponse)
async def get_profile(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get philosophical profile for a session. Creates one if it doesn't exist."""
    # Verify session ownership
    if not await verify_session_ownership(session_id, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    service = ProfileService(db)
    profile = await service.get_profile(UUID(session_id))
    
    # Create profile if it doesn't exist
    if not profile:
        from app.database.repositories.profile_repo import ProfileRepository
        profile_repo = ProfileRepository(db)
        profile = await profile_repo.create(UUID(session_id))
    
    return {
        "id": str(profile.id),
        "session_id": str(profile.session_id),
        "alignment_scores": profile.alignment_scores or {},
        "choice_patterns": profile.choice_patterns or [],
        "dominant_traditions": profile.dominant_traditions or [],
        "created_at": profile.created_at.isoformat(),
        "updated_at": profile.updated_at.isoformat() if profile.updated_at else None
    }


@router.post("/{session_id}/analyze-choice", response_model=AnalyzeChoiceResponse)
async def analyze_choice(
    session_id: str,
    request: AnalyzeChoiceRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Analyze a choice and update philosophical profile"""
    # Verify session ownership
    if not await verify_session_ownership(session_id, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    service = ProfileService(db)
    
    try:
        result = await service.analyze_choice(
            session_id=UUID(session_id),
            choice_text=request.choice_text,
            choice_type=request.choice_type,
            context=request.context,
            mentor_id=request.mentor_id
        )
        
        # Get updated profile
        updated_profile = await service.get_profile(UUID(session_id))
        
        return {
            "impact": {
                "alignment_changes": result["alignment_changes"],
                "pattern_detected": result["pattern_detected"]
            },
            "updated_profile": {
                "alignment_scores": updated_profile.alignment_scores if updated_profile else {},
                "choice_patterns": updated_profile.choice_patterns if updated_profile else [],
                "dominant_traditions": updated_profile.dominant_traditions if updated_profile else []
            }
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid alignment score updates: {str(e)}"
        )

