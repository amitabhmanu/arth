import pytest
from unittest.mock import AsyncMock
from uuid import uuid4
from datetime import datetime, timezone
from app.services.region_service import RegionService
from app.models.region import RegionState, LocationState


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def region_service(mock_session):
    return RegionService(mock_session)


@pytest.fixture
def sample_region_state():
    return RegionState(
        id=uuid4(),
        session_id=uuid4(),
        region_id="mountain_monasteries",
        region_state={"mood": "peaceful"},
        visual_changes=[],
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )


@pytest.mark.asyncio
async def test_get_region_state(region_service, mock_session, sample_region_state):
    """Test getting region state"""
    session_id = str(sample_region_state.session_id)
    region_id = sample_region_state.region_id
    
    mock_repo = region_service.region_repo
    mock_repo.get_by_region = AsyncMock(return_value=sample_region_state)
    
    result = await region_service.get_region_state(session_id, region_id)
    
    assert result == sample_region_state
    from uuid import UUID
    mock_repo.get_by_region.assert_called_once_with(UUID(session_id), region_id)


@pytest.mark.asyncio
async def test_create_region_state(region_service, mock_session):
    """Test creating a new region state"""
    session_id = str(uuid4())
    region_id = "mountain_monasteries"
    
    mock_repo = region_service.region_repo
    created_state = RegionState(
        id=uuid4(),
        session_id=uuid4(),
        region_id=region_id,
        region_state={},
        visual_changes=[],
        created_at=datetime.now(timezone.utc)
    )
    mock_repo.create = AsyncMock(return_value=created_state)
    
    result = await region_service.create_region_state(session_id, region_id)
    
    assert result == created_state
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_update_region_state(region_service, mock_session, sample_region_state):
    """Test updating region state"""
    session_id = str(sample_region_state.session_id)
    region_id = sample_region_state.region_id
    changes = {"mood": "contemplative", "visitor_count": 1}
    visual_change = {
        "description": "A new path has appeared",
        "visual_indicator": "new_path"
    }
    
    mock_repo = region_service.region_repo
    mock_repo.get_by_region = AsyncMock(return_value=sample_region_state)
    mock_repo.update = AsyncMock(return_value=sample_region_state)
    
    result = await region_service.update_region_state(
        session_id, region_id, changes, visual_change
    )
    
    assert result is not None
    mock_repo.update.assert_called_once()


@pytest.mark.asyncio
async def test_visit_location(region_service, mock_session, sample_region_state):
    """Test visiting a location"""
    session_id = str(sample_region_state.session_id)
    region_id = sample_region_state.region_id
    location_id = "temple_garden"
    
    mock_repo = region_service.region_repo
    mock_repo.get_by_region = AsyncMock(return_value=sample_region_state)
    location_state = LocationState(
        id=uuid4(),
        region_state_id=sample_region_state.id,
        location_id=location_id,
        location_state={"visited": True, "visit_count": 1},
        created_at=datetime.now(timezone.utc)
    )
    mock_repo.get_location_state = AsyncMock(return_value=None)
    mock_repo.create_location_state = AsyncMock(return_value=location_state)
    
    result = await region_service.visit_location(session_id, region_id, location_id)
    
    assert result is not None
    mock_repo.create_location_state.assert_called_once()

