from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.npc_schedule_repo import NPCScheduleRepository
from app.database.repositories.npc_repo import NPCRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.npc_schedule_service import NPCScheduleService
from app.services.time_of_day_service import TimeOfDayService
from app.database.repositories.time_of_day_repo import TimeOfDayRepository
from typing import Optional, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/npc-schedules", tags=["npc-schedules"])


class UpdateRoutineRequest(BaseModel):
    routine: Dict[str, Any]


@router.get("/{session_id}/locations")
async def get_npc_locations(
    session_id: str,
    region_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get locations of all NPCs for current time phase"""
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
        
        # Get current time phase
        time_of_day_repo = TimeOfDayRepository(db)
        time_of_day_service = TimeOfDayService(time_of_day_repo)
        current_time = await time_of_day_service.get_current_time(UUID(session_id))
        
        schedule_repo = NPCScheduleRepository(db)
        npc_repo = NPCRepository(db)
        schedule_service = NPCScheduleService(schedule_repo, npc_repo)
        
        result = await schedule_service.get_all_npc_locations(
            UUID(session_id),
            current_time["current_phase"],
            region_id
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get NPC locations: {str(e)}"
        )


@router.get("/{session_id}/npc/{npc_id}/location")
async def get_npc_location(
    session_id: str,
    npc_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current location of a specific NPC"""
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
        
        # Get current time phase
        time_of_day_repo = TimeOfDayRepository(db)
        time_of_day_service = TimeOfDayService(time_of_day_repo)
        current_time = await time_of_day_service.get_current_time(UUID(session_id))
        
        schedule_repo = NPCScheduleRepository(db)
        npc_repo = NPCRepository(db)
        schedule_service = NPCScheduleService(schedule_repo, npc_repo)
        
        result = await schedule_service.get_npc_location(
            UUID(session_id),
            UUID(npc_id),
            current_time["current_phase"]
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
            detail=f"Failed to get NPC location: {str(e)}"
        )


@router.post("/{session_id}/npc/{npc_id}/initialize")
async def initialize_npc_schedule(
    session_id: str,
    npc_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Initialize schedule for an NPC"""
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
        
        schedule_repo = NPCScheduleRepository(db)
        npc_repo = NPCRepository(db)
        schedule_service = NPCScheduleService(schedule_repo, npc_repo)
        
        result = await schedule_service.initialize_npc_schedule(
            UUID(session_id),
            UUID(npc_id)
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
            detail=f"Failed to initialize NPC schedule: {str(e)}"
        )


@router.put("/{session_id}/npc/{npc_id}/routine")
async def update_npc_routine(
    session_id: str,
    npc_id: str,
    request: UpdateRoutineRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update an NPC's routine"""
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
        
        schedule_repo = NPCScheduleRepository(db)
        npc_repo = NPCRepository(db)
        schedule_service = NPCScheduleService(schedule_repo, npc_repo)
        
        result = await schedule_service.update_npc_routine(
            UUID(npc_id),
            request.routine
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
            detail=f"Failed to update NPC routine: {str(e)}"
        )

