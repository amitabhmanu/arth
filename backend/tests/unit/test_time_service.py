import pytest
from unittest.mock import AsyncMock
from uuid import uuid4
from datetime import date, datetime, timezone
from app.services.time_service import TimeService
from app.models.time import TimeAllocation
from app.models.attention_progression import AttentionProgression
from unittest.mock import MagicMock


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def time_service(mock_session):
    return TimeService(mock_session)


@pytest.fixture
def sample_time_allocation():
    return TimeAllocation(
        id=uuid4(),
        session_id=uuid4(),
        allocation_date=date.today(),
        total_attention_points=7,  # Updated from 5
        used_attention_points=2,
        activities=[],
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )


@pytest.mark.asyncio
async def test_get_time_allocation(time_service, mock_session, sample_time_allocation):
    """Test getting time allocation"""
    session_id = str(sample_time_allocation.session_id)
    
    mock_repo = time_service.time_repo
    mock_repo.get_by_date = AsyncMock(return_value=sample_time_allocation)
    
    result = await time_service.get_time_allocation(session_id)
    
    assert result == sample_time_allocation
    mock_repo.get_by_date.assert_called_once()


@pytest.mark.asyncio
async def test_create_time_allocation(time_service, mock_session):
    """Test creating a new time allocation"""
    session_id = str(uuid4())
    
    # Mock progression
    progression = AttentionProgression(
        id=uuid4(),
        session_id=uuid4(),
        base_points=7,
        bonus_points=0,
        total_points=7,
        progression_level=1,
        unlocked_achievements=[]
    )
    
    mock_prog_repo = time_service.progression_repo
    mock_prog_repo.get_or_create = AsyncMock(return_value=progression)
    
    mock_repo = time_service.time_repo
    created_allocation = TimeAllocation(
        id=uuid4(),
        session_id=uuid4(),
        allocation_date=date.today(),
        total_attention_points=7,  # Updated from 5
        used_attention_points=0,
        activities=[],
        created_at=datetime.now(timezone.utc)
    )
    mock_repo.create = AsyncMock(return_value=created_allocation)
    
    result = await time_service.create_time_allocation(session_id)
    
    assert result == created_allocation
    assert result.total_attention_points == 7
    mock_prog_repo.get_or_create.assert_called_once()
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_allocate_activity_success(time_service, mock_session, sample_time_allocation):
    """Test successfully allocating an activity"""
    session_id = str(sample_time_allocation.session_id)
    
    mock_repo = time_service.time_repo
    mock_repo.get_by_date = AsyncMock(return_value=sample_time_allocation)
    updated_allocation = TimeAllocation(
        id=sample_time_allocation.id,
        session_id=sample_time_allocation.session_id,
        allocation_date=sample_time_allocation.allocation_date,
        total_attention_points=7,  # Updated from 5
        used_attention_points=3,  # 2 + 1
        activities=[{
            "id": "act_1",
            "type": "dialogue",
            "cost": 1,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }],
        created_at=sample_time_allocation.created_at
    )
    mock_repo.update = AsyncMock(return_value=updated_allocation)
    
    result = await time_service.allocate_activity(
        session_id, "dialogue", 1, None, None
    )
    
    assert result is not None
    assert result.used_attention_points == 3
    mock_repo.update.assert_called_once()


@pytest.mark.asyncio
async def test_allocate_activity_insufficient_points(time_service, mock_session, sample_time_allocation):
    """Test allocating activity with insufficient points"""
    session_id = str(sample_time_allocation.session_id)
    sample_time_allocation.used_attention_points = 7  # All points used
    
    mock_repo = time_service.time_repo
    mock_repo.get_by_date = AsyncMock(return_value=sample_time_allocation)
    
    with pytest.raises(ValueError, match="Insufficient attention points"):
        await time_service.allocate_activity(
            session_id, "dialogue", 1, None, None
        )


@pytest.mark.asyncio
async def test_check_can_perform_activity(time_service, mock_session, sample_time_allocation):
    """Test checking if activity can be performed"""
    session_id = str(sample_time_allocation.session_id)
    
    mock_repo = time_service.time_repo
    mock_repo.get_by_date = AsyncMock(return_value=sample_time_allocation)
    
    # Should have 5 remaining points (7 - 2)
    can_perform = await time_service.check_can_perform_activity(session_id, 3)
    assert can_perform is True
    
    can_perform = await time_service.check_can_perform_activity(session_id, 6)
    assert can_perform is False


@pytest.mark.asyncio
async def test_create_time_allocation_with_progression(time_service, mock_session):
    """Test creating time allocation uses progression system"""
    session_id = str(uuid4())
    
    # Mock progression
    progression = AttentionProgression(
        id=uuid4(),
        session_id=uuid4(),
        base_points=7,
        bonus_points=2,
        total_points=9,
        progression_level=1,
        unlocked_achievements=[]
    )
    
    mock_prog_repo = time_service.progression_repo
    mock_prog_repo.get_or_create = AsyncMock(return_value=progression)
    
    mock_repo = time_service.time_repo
    created_allocation = TimeAllocation(
        id=uuid4(),
        session_id=uuid4(),
        allocation_date=date.today(),
        total_attention_points=9,  # From progression
        used_attention_points=0,
        activities=[],
        created_at=datetime.now(timezone.utc)
    )
    mock_repo.create = AsyncMock(return_value=created_allocation)
    
    result = await time_service.create_time_allocation(session_id)
    
    assert result.total_attention_points == 9
    mock_prog_repo.get_or_create.assert_called_once()
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_get_progression(time_service, mock_session):
    """Test getting progression information"""
    session_id = str(uuid4())
    
    progression = AttentionProgression(
        id=uuid4(),
        session_id=uuid4(),
        base_points=7,
        bonus_points=2,
        total_points=9,
        progression_level=2,
        unlocked_achievements=["relationship_level_3", "synthesis_completed"]
    )
    
    mock_prog_repo = time_service.progression_repo
    mock_prog_repo.get_or_create = AsyncMock(return_value=progression)
    
    result = await time_service.get_progression(session_id)
    
    assert result["base_points"] == 7
    assert result["bonus_points"] == 2
    assert result["total_points"] == 9
    assert result["progression_level"] == 2
    assert len(result["unlocked_achievements"]) == 2

