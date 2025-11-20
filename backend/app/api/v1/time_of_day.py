from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.time_of_day_repo import TimeOfDayRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.time_of_day_service import TimeOfDayService
from typing import Optional, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/time-of-day", tags=["time-of-day"])


@router.get("/{session_id}")
async def get_current_time(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current time of day state"""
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
        
        time_of_day_repo = TimeOfDayRepository(db)
        time_of_day_service = TimeOfDayService(time_of_day_repo)
        
        result = await time_of_day_service.get_current_time(UUID(session_id))
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get time of day: {str(e)}"
        )


@router.post("/{session_id}/advance")
async def advance_phase(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Advance to the next phase of the day"""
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
        
        time_of_day_repo = TimeOfDayRepository(db)
        time_of_day_service = TimeOfDayService(time_of_day_repo)
        
        result = await time_of_day_service.advance_phase(UUID(session_id))
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to advance phase: {str(e)}"
        )


@router.post("/{session_id}/activity")
async def record_activity(
    session_id: str,
    activity_type: str,
    activity_data: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Record an activity in the current phase"""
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
        
        time_of_day_repo = TimeOfDayRepository(db)
        time_of_day_service = TimeOfDayService(time_of_day_repo)
        
        # Get current phase to validate activity
        current_time = await time_of_day_service.get_current_time(UUID(session_id))
        
        if not time_of_day_service.is_activity_available(activity_type, current_time["current_phase"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Activity '{activity_type}' is not available during {current_time['current_phase']}"
            )
        
        result = await time_of_day_service.record_activity(
            UUID(session_id),
            activity_type,
            activity_data
        )
        
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record activity: {str(e)}"
        )

