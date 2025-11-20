from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.region_service import RegionService
from app.services.time_service import TimeService
from app.database.repositories.session_repo import SessionRepository
from typing import List, Optional, Dict, Any
import json
import os
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/regions", tags=["regions"])


class Location(BaseModel):
    id: str
    name: str
    description: str


class Region(BaseModel):
    id: str
    name: str
    description: str
    philosophy: str
    mentor_id: Optional[str] = None
    locations: List[Location]


class RegionStateResponse(BaseModel):
    id: str
    session_id: str
    region_id: str
    region_state: Dict[str, Any]
    visual_changes: List[Dict[str, Any]]
    locations: Optional[Dict[str, Dict[str, Any]]] = None
    created_at: str
    updated_at: Optional[str]


class TravelRequest(BaseModel):
    region_id: str
    location_id: Optional[str] = None


class TravelResponse(BaseModel):
    success: bool
    new_region_id: str
    attention_cost: int
    remaining_points: int


def load_region_data(region_id: str) -> Optional[Dict]:
    """Load region data from JSON file"""
    data_dir = os.path.join(os.path.dirname(__file__), "../../../data/regions")
    file_path = os.path.join(data_dir, f"{region_id}.json")
    
    if not os.path.exists(file_path):
        return None
    
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_available_regions() -> List[str]:
    """Get list of available region IDs by scanning the data directory"""
    data_dir = os.path.join(os.path.dirname(__file__), "../../../data/regions")
    
    if not os.path.exists(data_dir):
        return []
    
    regions = []
    for file in os.listdir(data_dir):
        if file.endswith('.json'):
            region_id = file[:-5]  # Remove .json extension
            regions.append(region_id)
    
    return sorted(regions)


@router.get("", response_model=List[Region])
async def list_regions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all available regions"""
    region_ids = get_available_regions()
    regions = []
    
    for region_id in region_ids:
        data = load_region_data(region_id)
        if data:
            locations = [
                Location(**loc) for loc in data.get("locations", [])
            ]
            regions.append(Region(
                id=data.get("id", region_id),
                name=data.get("name", region_id),
                description=data.get("description", ""),
                philosophy=data.get("philosophy", ""),
                mentor_id=data.get("mentor_id"),
                locations=locations
            ))
    
    return regions


@router.get("/{region_id}", response_model=Region)
async def get_region(
    region_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get region details"""
    data = load_region_data(region_id)
    
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Region not found"
        )
    
    locations = [
        Location(**loc) for loc in data.get("locations", [])
    ]
    
    return Region(
        id=data.get("id", region_id),
        name=data.get("name", region_id),
        description=data.get("description", ""),
        philosophy=data.get("philosophy", ""),
        mentor_id=data.get("mentor_id"),
        locations=locations
    )


@router.get("/session/{session_id}/current")
async def get_current_region(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current region for a session"""
    # TODO: Verify session belongs to user
    session_repo = SessionRepository(db)
    from uuid import UUID
    session = await session_repo.get_by_id(UUID(session_id))
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if not session.current_region_id:
        return {"region_id": None, "region": None}
    
    region_data = load_region_data(session.current_region_id)
    if not region_data:
        return {"region_id": session.current_region_id, "region": None}
    
    locations = [
        Location(**loc) for loc in region_data.get("locations", [])
    ]
    
    return {
        "region_id": session.current_region_id,
        "region": Region(
            id=region_data.get("id", session.current_region_id),
            name=region_data.get("name", session.current_region_id),
            description=region_data.get("description", ""),
            philosophy=region_data.get("philosophy", ""),
            mentor_id=region_data.get("mentor_id"),
            locations=locations
        )
    }


@router.post("/session/{session_id}/travel", response_model=TravelResponse)
async def travel_to_region(
    session_id: str,
    request: TravelRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Travel to a region (costs attention points)"""
    # TODO: Verify session belongs to user
    from uuid import UUID
    
    # Check if region exists
    region_data = load_region_data(request.region_id)
    if not region_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Region not found"
        )
    
    # Check time allocation
    time_service = TimeService(db)
    can_travel = await time_service.check_can_perform_activity(session_id, cost=1)
    
    if not can_travel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient attention points for travel"
        )
    
    # Allocate travel activity
    allocation = await time_service.allocate_activity(
        session_id,
        activity_type="travel",
        cost=1,
        region_id=request.region_id
    )
    
    # Update session current region
    session_repo = SessionRepository(db)
    await session_repo.update(UUID(session_id), {
        "current_region_id": request.region_id
    })
    
    # Visit location if specified
    region_service = RegionService(db)
    if request.location_id:
        await region_service.visit_location(session_id, request.region_id, request.location_id)
    
    return {
        "success": True,
        "new_region_id": request.region_id,
        "attention_cost": 1,
        "remaining_points": allocation.total_attention_points - allocation.used_attention_points
    }


@router.get("/session/{session_id}/region-state/{region_id}", response_model=RegionStateResponse)
async def get_region_state(
    session_id: str,
    region_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get region state for a session and region"""
    # TODO: Verify session belongs to user
    from app.database.repositories.region_repo import RegionRepository
    
    service = RegionService(db)
    region_state = await service.get_region_state(session_id, region_id)
    
    if not region_state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Region state not found"
        )
    
    # Get all location states for this region
    region_repo = RegionRepository(db)
    location_states = await region_repo.get_all_location_states(region_state.id)
    
    # Format location states
    locations_dict = {}
    for loc_state in location_states:
        loc_data = loc_state.location_state or {}
        locations_dict[loc_state.location_id] = {
            "locationId": loc_state.location_id,
            "state": loc_data.get("state", {}),
            "visited": loc_data.get("visited", False),
            "visitCount": loc_data.get("visit_count", 0),
            "lastVisited": loc_data.get("last_visited")
        }
    
    return {
        "id": str(region_state.id),
        "session_id": str(region_state.session_id),
        "region_id": region_state.region_id,
        "region_state": region_state.region_state or {},
        "visual_changes": region_state.visual_changes or [],
        "locations": locations_dict,
        "created_at": region_state.created_at.isoformat(),
        "updated_at": region_state.updated_at.isoformat() if region_state.updated_at else None
    }


@router.get("/session/{session_id}/region-state/{region_id}/history")
async def get_region_history(
    session_id: str,
    region_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get change history for a region"""
    # TODO: Verify session belongs to user
    service = RegionService(db)
    region_state = await service.get_region_state(session_id, region_id)
    
    if not region_state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Region state not found"
        )
    
    return {
        "region_id": region_id,
        "visual_changes": region_state.visual_changes or [],
        "region_state": region_state.region_state or {}
    }


@router.post("/session/{session_id}/region/{region_id}/visit-location/{location_id}")
async def visit_location(
    session_id: str,
    region_id: str,
    location_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Visit a location within a region (costs 1 attention point for exploration)"""
    # TODO: Verify session belongs to user
    from uuid import UUID
    
    # Verify session is in this region
    session_repo = SessionRepository(db)
    session = await session_repo.get_by_id(UUID(session_id))
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session.current_region_id != region_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must be in the region to visit its locations"
        )
    
    # Check and allocate attention points for exploration
    time_service = TimeService(db)
    can_explore = await time_service.check_can_perform_activity(session_id, cost=1)
    
    if not can_explore:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient attention points for exploration"
        )
    
    # Allocate exploration activity
    await time_service.allocate_activity(
        session_id,
        activity_type="exploration",
        cost=1,
        region_id=region_id,
        location_id=location_id
    )
    
    # Visit the location
    service = RegionService(db)
    location_state, triggered_events = await service.visit_location(session_id, region_id, location_id, db)
    
    visit_count = location_state.location_state.get("visit_count", 1) if location_state.location_state else 1
    
    # Process event effects (unlocks, etc.)
    from app.services.location_event_service import LocationEventService
    event_service = LocationEventService(db)
    all_unlocks = []
    for event in triggered_events:
        effects = await event_service.process_event_effects(event, session_id, location_id)
        all_unlocks.extend(effects.get("unlocks", []))
    
    # Generate journal entries for location visit
    from app.services.journal_service import JournalService
    from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
    from app.services.llm_service import LLMService
    from app.config import settings
    
    journal_repo = JournalRepository(db)
    reflection_prompt_repo = ReflectionPromptRepository(db)
    llm_service = LLMService(api_key=settings.openai_api_key)
    journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
    
    # Load location data for context
    region_data = load_region_data(region_id)
    location_data = None
    if region_data:
        locations = region_data.get("locations", [])
        location_data = next(
            (loc for loc in locations if loc.get("id") == location_id),
            None
        )
    
    # Generate journal entry for each triggered event
    for event in triggered_events:
        if event.get("effects", {}).get("journal_entry", False):
            context = {
                "location_id": location_id,
                "location_name": location_data.get("name") if location_data else location_id,
                "location_description": location_data.get("description") if location_data else "",
                "visit_count": visit_count,
                "event": event,
                "region_id": region_id
            }
            
            try:
                await journal_service.generate_auto_entry(
                    UUID(session_id),
                    trigger=f"location_visit:{location_id}:{event.get('id')}",
                    context=context
                )
            except Exception as e:
                logger.error(f"Failed to generate journal entry for location visit: {e}")
    
    # Check for investigation triggers based on location visit
    from app.services.investigation_service import InvestigationService
    from app.database.repositories.relationship_repo import RelationshipRepository
    
    relationship_repo = RelationshipRepository(db)
    investigation_service = InvestigationService(
        db,
        relationship_repo,
        journal_service
    )
    
    # Get relationships for trigger checking
    relationships = await relationship_repo.get_all(UUID(session_id))
    relationship_levels = {
        str(rel.mentor_id): rel.understanding_level 
        for rel in relationships
    }
    
    # Check discovery triggers with location context
    location_description = location_data.get("description", "") if location_data else ""
    discoverable_investigations = await investigation_service.check_discovery_triggers(
        UUID(session_id),
        region=region_id,
        observations=[location_description] if location_description else [],
        relationship_levels=relationship_levels,
        location_id=location_id,
        visit_count=visit_count
    )
    
    # Format discoverable investigations for response
    investigations_response = [
        {
            "id": inv.get("investigation_id"),
            "title": inv.get("title", inv.get("investigation_id"))
        }
        for inv in discoverable_investigations
    ]
    
    # Format triggered events for response
    events_response = [
        {
            "id": event.get("id"),
            "title": event.get("title"),
            "description": event.get("description")
        }
        for event in triggered_events
    ]
    
    return {
        "success": True,
        "location_id": location_id,
        "visited": True,
        "visit_count": visit_count,
        "attention_points_used": 1,
        "triggered_events": events_response,
        "unlocks": all_unlocks,
        "discoverable_investigations": investigations_response
    }
