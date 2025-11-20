from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.session_service import SessionService
from typing import List, Optional

router = APIRouter(prefix="/sessions", tags=["sessions"])


class CreateSessionRequest(BaseModel):
    session_name: Optional[str] = "ARTH"


class UpdateSessionRequest(BaseModel):
    session_name: Optional[str] = None
    game_state: Optional[dict] = None


class SessionResponse(BaseModel):
    id: str
    session_name: str
    game_state: dict
    current_mentor_id: Optional[str]
    created_at: str
    updated_at: Optional[str]
    last_played_at: str


class SessionListItem(BaseModel):
    id: str
    session_name: str
    current_mentor_id: Optional[str]
    created_at: str
    last_played_at: str


@router.get("", response_model=List[SessionListItem])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all game sessions for the current user"""
    service = SessionService(db)
    sessions = await service.list_sessions(current_user)
    return sessions


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    request: CreateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new game session
    
    Music generation is triggered in the background and doesn't block this response.
    Music files will be available at /api/v1/music/{session_id}/{track_name}.wav
    once generation completes (typically 5-10 minutes).
    """
    service = SessionService(db)
    session = await service.create_session(
        current_user,
        session_name=request.session_name or "ARTH"
    )
    return session


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific game session"""
    service = SessionService(db)
    session = await service.get_session(session_id, current_user)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return session


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: str,
    request: UpdateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a game session"""
    service = SessionService(db)
    
    updates = {}
    if request.session_name is not None:
        updates["session_name"] = request.session_name
    if request.game_state is not None:
        updates["game_state"] = request.game_state
    
    session = await service.update_session(session_id, current_user, updates)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a game session"""
    service = SessionService(db)
    deleted = await service.delete_session(session_id, current_user)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

