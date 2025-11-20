from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.replayability_service import ReplayabilityService
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

router = APIRouter(prefix="/replayability", tags=["replayability"])


class NewGamePlusRequest(BaseModel):
    source_session_id: str
    session_name: Optional[str] = None
    challenge_mode: Optional[str] = None
    selected_path: Optional[str] = None


class ChallengeModeRequest(BaseModel):
    challenge_mode: str
    session_name: Optional[str] = None
    selected_path: Optional[str] = None


class PathSelectionRequest(BaseModel):
    selected_path: str
    session_name: Optional[str] = None


@router.get("/challenge-modes")
async def get_challenge_modes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of available challenge modes"""
    service = ReplayabilityService(db)
    return {
        "challenge_modes": service.get_available_challenge_modes()
    }


@router.get("/starting-paths")
async def get_starting_paths(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of available starting paths"""
    service = ReplayabilityService(db)
    return {
        "starting_paths": service.get_available_paths()
    }


@router.post("/new-game-plus")
async def create_new_game_plus(
    request: NewGamePlusRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a New Game+ session with bonuses from a completed game"""
    try:
        service = ReplayabilityService(db)
        result = await service.create_new_game_plus(
            user=current_user,
            source_session_id=UUID(request.source_session_id),
            session_name=request.session_name,
            challenge_mode=request.challenge_mode,
            selected_path=request.selected_path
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
            detail=f"Error creating New Game+: {str(e)}"
        )


@router.post("/challenge-mode")
async def create_challenge_mode_session(
    request: ChallengeModeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new session with a challenge mode"""
    try:
        service = ReplayabilityService(db)
        result = await service.create_challenge_mode_session(
            user=current_user,
            challenge_mode=request.challenge_mode,
            session_name=request.session_name,
            selected_path=request.selected_path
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
            detail=f"Error creating challenge mode session: {str(e)}"
        )


@router.post("/path-selection")
async def create_path_selected_session(
    request: PathSelectionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new session with a selected starting path"""
    try:
        service = ReplayabilityService(db)
        result = await service.create_path_selected_session(
            user=current_user,
            selected_path=request.selected_path,
            session_name=request.session_name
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
            detail=f"Error creating path-selected session: {str(e)}"
        )

