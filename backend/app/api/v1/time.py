from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.time_service import TimeService
from typing import Optional, List, Dict, Any
from datetime import date

router = APIRouter(prefix="/time", tags=["time"])


class Activity(BaseModel):
    type: str  # 'dialogue', 'exploration', 'travel', 'reflection'
    cost: int
    region_id: Optional[str] = None
    mentor_id: Optional[str] = None


class AllocateActivityRequest(BaseModel):
    activity_type: str
    cost: int
    region_id: Optional[str] = None
    mentor_id: Optional[str] = None
    location_id: Optional[str] = None


class TimeAllocationResponse(BaseModel):
    id: str
    session_id: str
    allocation_date: str
    total_attention_points: int
    used_attention_points: int
    remaining_points: int
    activities: List[Dict[str, Any]]
    created_at: str
    updated_at: Optional[str]


@router.get("/{session_id}/status", response_model=TimeAllocationResponse)
async def get_time_status(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current time allocation status"""
    # TODO: Verify session belongs to user
    service = TimeService(db)
    allocation = await service.get_time_allocation(session_id)
    
    if not allocation:
        # Create default allocation
        allocation = await service.create_time_allocation(session_id)
    
    return {
        "id": str(allocation.id),
        "session_id": str(allocation.session_id),
        "allocation_date": allocation.allocation_date.isoformat(),
        "total_attention_points": allocation.total_attention_points,
        "used_attention_points": allocation.used_attention_points,
        "remaining_points": allocation.total_attention_points - allocation.used_attention_points,
        "activities": allocation.activities or [],
        "created_at": allocation.created_at.isoformat(),
        "updated_at": allocation.updated_at.isoformat() if allocation.updated_at else None
    }


@router.post("/{session_id}/allocate", response_model=TimeAllocationResponse)
async def allocate_activity(
    session_id: str,
    request: AllocateActivityRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Allocate an activity (deduct attention points)"""
    # TODO: Verify session belongs to user
    service = TimeService(db)
    
    try:
        allocation = await service.allocate_activity(
            session_id,
            activity_type=request.activity_type,
            cost=request.cost,
            region_id=request.region_id,
            mentor_id=request.mentor_id,
            location_id=request.location_id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    return {
        "id": str(allocation.id),
        "session_id": str(allocation.session_id),
        "allocation_date": allocation.allocation_date.isoformat(),
        "total_attention_points": allocation.total_attention_points,
        "used_attention_points": allocation.used_attention_points,
        "remaining_points": allocation.total_attention_points - allocation.used_attention_points,
        "activities": allocation.activities or [],
        "created_at": allocation.created_at.isoformat(),
        "updated_at": allocation.updated_at.isoformat() if allocation.updated_at else None
    }


@router.post("/{session_id}/reset", response_model=TimeAllocationResponse)
async def reset_day(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Reset attention points for a new day (admin/testing)"""
    # TODO: Verify session belongs to user
    # TODO: Add admin check
    service = TimeService(db)
    allocation = await service.reset_day(session_id)
    
    return {
        "id": str(allocation.id),
        "session_id": str(allocation.session_id),
        "allocation_date": allocation.allocation_date.isoformat(),
        "total_attention_points": allocation.total_attention_points,
        "used_attention_points": allocation.used_attention_points,
        "remaining_points": allocation.total_attention_points - allocation.used_attention_points,
        "activities": allocation.activities or [],
        "created_at": allocation.created_at.isoformat(),
        "updated_at": allocation.updated_at.isoformat() if allocation.updated_at else None
    }


class AttentionProgressionResponse(BaseModel):
    base_points: int
    bonus_points: int
    total_points: int
    progression_level: int
    unlocked_achievements: List[str]


@router.get("/{session_id}/progression", response_model=AttentionProgressionResponse)
async def get_progression(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get attention point progression information"""
    # TODO: Verify session belongs to user
    service = TimeService(db)
    progression = await service.get_progression(session_id)
    
    return progression
