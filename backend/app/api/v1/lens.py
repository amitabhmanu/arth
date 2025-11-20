from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.session_repo import SessionRepository
from app.services.lens_service import LensService
from typing import Optional
from uuid import UUID

router = APIRouter(prefix="/lens", tags=["lens"])


class SetLensRequest(BaseModel):
    lens: str


@router.get("/available")
async def get_available_lenses(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all available philosophical lenses"""
    session_repo = SessionRepository(db)
    lens_service = LensService(session_repo)
    return await lens_service.get_lens_info()


@router.get("/{session_id}/active")
async def get_active_lens(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the currently active lens for a session"""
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
        
        lens_service = LensService(session_repo)
        active_lens = await lens_service.get_active_lens(UUID(session_id))
        lens_info = await lens_service.get_lens_info(active_lens)
        
        return {
            "active_lens": active_lens,
            "lens_info": lens_info
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get active lens: {str(e)}"
        )


@router.post("/{session_id}/set")
async def set_active_lens(
    session_id: str,
    request: SetLensRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Set the active philosophical lens"""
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
        
        lens_service = LensService(session_repo)
        result = await lens_service.set_active_lens(
            UUID(session_id),
            request.lens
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
            detail=f"Failed to set lens: {str(e)}"
        )


@router.get("/{session_id}/history")
async def get_lens_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the history of lens switches for a session"""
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
        
        game_state = session.game_state or {}
        lens_state = game_state.get("lens", {})
        lens_history = lens_state.get("lens_history", [])
        
        return {
            "history": lens_history,
            "total_switches": len(lens_history)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get lens history: {str(e)}"
        )

