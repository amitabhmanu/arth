from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.achievement_service import AchievementService
from typing import Optional, List, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/achievements", tags=["achievements"])


class AchievementResponse(BaseModel):
    id: str
    session_id: str
    achievement_type: str
    unlocked_at: str
    metadata: Dict[str, Any]


class UnlockAchievementRequest(BaseModel):
    achievement_type: str
    metadata: Optional[Dict[str, Any]] = None


@router.get("/{session_id}", response_model=List[AchievementResponse])
async def get_achievements(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all achievements for a session"""
    # TODO: Verify session belongs to user
    service = AchievementService(db)
    achievements = await service.get_achievements(UUID(session_id))
    
    return [
        {
            "id": str(ach.id),
            "session_id": str(ach.session_id),
            "achievement_type": ach.achievement_type,
            "unlocked_at": ach.unlocked_at.isoformat(),
            "metadata": ach.achievement_metadata or {}
        }
        for ach in achievements
    ]


@router.post("/{session_id}/unlock", response_model=AchievementResponse)
async def unlock_achievement(
    session_id: str,
    request: UnlockAchievementRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Unlock an achievement"""
    # TODO: Verify session belongs to user
    service = AchievementService(db)
    
    achievement = await service.unlock_achievement(
        UUID(session_id),
        request.achievement_type,
        request.metadata
    )
    
    if not achievement:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to unlock achievement"
        )
    
    return {
        "id": str(achievement.id),
        "session_id": str(achievement.session_id),
        "achievement_type": achievement.achievement_type,
        "unlocked_at": achievement.unlocked_at.isoformat(),
        "metadata": achievement.achievement_metadata or {}
    }


@router.post("/{session_id}/check", response_model=List[AchievementResponse])
async def check_achievements(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Check for new achievements and unlock them"""
    # TODO: Verify session belongs to user
    service = AchievementService(db)
    newly_unlocked = await service.check_and_unlock_achievements(UUID(session_id))
    
    return [
        {
            "id": str(ach.id),
            "session_id": str(ach.session_id),
            "achievement_type": ach.achievement_type,
            "unlocked_at": ach.unlocked_at.isoformat(),
            "metadata": ach.achievement_metadata or {}
        }
        for ach in newly_unlocked
    ]

