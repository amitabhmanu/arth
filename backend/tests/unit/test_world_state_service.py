import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from datetime import datetime, timedelta, timezone
from app.services.world_state_service import WorldStateService
from app.models.world_state import WorldState


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def world_state_service(mock_session):
    return WorldStateService(mock_session)


@pytest.fixture
def sample_world_state():
    return WorldState(
        id=uuid4(),
        session_id=uuid4(),
        global_state={"mountain_monasteries": {"help_given": True}},
        consequence_queue=[],
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )


@pytest.mark.asyncio
async def test_get_world_state(world_state_service, mock_session, sample_world_state):
    """Test getting world state for a session"""
    mock_repo = world_state_service.world_state_repo
    mock_repo.get_by_session = AsyncMock(return_value=sample_world_state)
    
    result = await world_state_service.get_world_state(str(sample_world_state.session_id))
    
    assert result == sample_world_state
    mock_repo.get_by_session.assert_called_once()


@pytest.mark.asyncio
async def test_create_world_state(world_state_service, mock_session):
    """Test creating a new world state"""
    session_id = str(uuid4())
    mock_repo = world_state_service.world_state_repo
    created_state = WorldState(
        id=uuid4(),
        session_id=uuid4(),
        global_state={},
        consequence_queue=[],
        created_at=datetime.now(timezone.utc)
    )
    mock_repo.create = AsyncMock(return_value=created_state)
    
    result = await world_state_service.create_world_state(session_id)
    
    assert result == created_state
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_update_world_state_with_immediate_consequences(world_state_service, mock_session, sample_world_state):
    """Test updating world state with immediate consequences"""
    session_id = str(sample_world_state.session_id)
    mock_repo = world_state_service.world_state_repo
    mock_repo.get_by_session = AsyncMock(return_value=sample_world_state)
    mock_repo.update = AsyncMock(return_value=sample_world_state)
    mock_repo.add_history = AsyncMock()
    
    consequences = [{
        "id": "cons_1",
        "type": "immediate",
        "trigger": "player_choice",
        "effects": [{
            "region_id": "mountain_monasteries",
            "changes": {"help_count": 2}
        }]
    }]
    
    result = await world_state_service.update_world_state(session_id, consequences)
    
    assert result is not None
    mock_repo.update.assert_called_once()
    mock_repo.add_history.assert_called_once()


@pytest.mark.asyncio
async def test_process_consequence_queue(world_state_service, mock_session, sample_world_state):
    """Test processing consequences in the queue"""
    session_id = str(sample_world_state.session_id)
    scheduled_time = datetime.now(timezone.utc) - timedelta(hours=1)  # Past time
    sample_world_state.consequence_queue = [{
        "id": "cons_1",
        "type": "short_term",
        "trigger": "player_choice",
        "effects": [{
            "region_id": "mountain_monasteries",
            "changes": {"promise_fulfilled": True}
        }],
        "scheduled_for": scheduled_time.isoformat()
    }]
    
    mock_repo = world_state_service.world_state_repo
    mock_repo.get_by_session = AsyncMock(return_value=sample_world_state)
    mock_repo.update = AsyncMock(return_value=sample_world_state)
    mock_repo.add_history = AsyncMock()
    
    result = await world_state_service.process_consequence_queue(session_id)
    
    assert result is not None
    mock_repo.update.assert_called_once()
    mock_repo.add_history.assert_called_once()

