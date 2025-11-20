from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService
from app.services.consequence_service import ConsequenceService
from typing import List, Optional, Dict, Any

router = APIRouter(prefix="/world-state", tags=["world-state"])


class ConsequenceEffect(BaseModel):
    region_id: str
    location_id: Optional[str] = None
    changes: Dict[str, Any]


class Consequence(BaseModel):
    id: str
    type: str  # 'immediate', 'short_term', 'long_term', 'ripple'
    trigger: str
    effects: List[ConsequenceEffect]
    scheduled_for: Optional[str] = None


class UpdateWorldStateRequest(BaseModel):
    trigger: str
    choice_id: Optional[str] = None
    consequences: List[Consequence]


class WorldStateResponse(BaseModel):
    id: str
    session_id: str
    global_state: Dict[str, Any]
    consequence_queue: List[Dict[str, Any]]
    created_at: str
    updated_at: Optional[str]


@router.get("/{session_id}", response_model=WorldStateResponse)
async def get_world_state(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get world state for a session. Creates it if it doesn't exist."""
    # TODO: Verify session belongs to user
    service = WorldStateService(db)
    world_state = await service.get_world_state(session_id)
    
    # Auto-create world state if it doesn't exist
    if not world_state:
        world_state = await service.create_world_state(session_id)
    
    return {
        "id": str(world_state.id),
        "session_id": str(world_state.session_id),
        "global_state": world_state.global_state or {},
        "consequence_queue": world_state.consequence_queue or [],
        "created_at": world_state.created_at.isoformat(),
        "updated_at": world_state.updated_at.isoformat() if world_state.updated_at else None
    }


@router.post("/{session_id}/update", response_model=WorldStateResponse)
async def update_world_state(
    session_id: str,
    request: UpdateWorldStateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update world state with consequences"""
    # TODO: Verify session belongs to user
    service = WorldStateService(db)
    region_service = RegionService(db)
    consequence_service = ConsequenceService(db, service, region_service)
    
    # Convert Pydantic models to dicts
    consequences = [c.dict() for c in request.consequences]
    
    # Apply consequences
    result = await consequence_service.apply_consequences(session_id, consequences)
    
    # Get updated world state
    world_state = await service.get_world_state(session_id)
    
    if not world_state:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update world state"
        )
    
    return {
        "id": str(world_state.id),
        "session_id": str(world_state.session_id),
        "global_state": world_state.global_state or {},
        "consequence_queue": world_state.consequence_queue or [],
        "created_at": world_state.created_at.isoformat(),
        "updated_at": world_state.updated_at.isoformat() if world_state.updated_at else None
    }


@router.post("/{session_id}/process-queue", response_model=WorldStateResponse)
async def process_consequence_queue(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Process consequences in the queue that are ready"""
    # TODO: Verify session belongs to user
    service = WorldStateService(db)
    world_state = await service.process_consequence_queue(session_id)
    
    # process_consequence_queue already auto-creates if needed, so this should not be None
    if not world_state:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process consequence queue"
        )
    
    return {
        "id": str(world_state.id),
        "session_id": str(world_state.session_id),
        "global_state": world_state.global_state or {},
        "consequence_queue": world_state.consequence_queue or [],
        "created_at": world_state.created_at.isoformat(),
        "updated_at": world_state.updated_at.isoformat() if world_state.updated_at else None
    }

