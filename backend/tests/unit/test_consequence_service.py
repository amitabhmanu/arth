import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from app.services.consequence_service import ConsequenceService
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def mock_world_state_service(mock_session):
    return MagicMock(spec=WorldStateService)


@pytest.fixture
def mock_region_service(mock_session):
    return MagicMock(spec=RegionService)


@pytest.fixture
def consequence_service(mock_session, mock_world_state_service, mock_region_service):
    return ConsequenceService(mock_session, mock_world_state_service, mock_region_service)


@pytest.mark.asyncio
async def test_calculate_consequences_help_keyword(consequence_service):
    """Test calculating consequences for help-related choices"""
    session_id = str(uuid4())
    choice_id = "choice_1"
    choice_text = "I want to help the monks"
    context = {
        "region_id": "mountain_monasteries",
        "mentor_id": "kenji"
    }
    
    consequences = await consequence_service.calculate_consequences(
        session_id, choice_id, choice_text, context
    )
    
    assert len(consequences) > 0
    assert any(c["type"] == "immediate" for c in consequences)


@pytest.mark.asyncio
async def test_calculate_consequences_promise_keyword(consequence_service):
    """Test calculating consequences for promise-related choices"""
    session_id = str(uuid4())
    choice_id = "choice_2"
    choice_text = "I promise to return"
    context = {
        "region_id": "coastal_cities",
        "mentor_id": "sage"
    }
    
    consequences = await consequence_service.calculate_consequences(
        session_id, choice_id, choice_text, context
    )
    
    assert len(consequences) > 0
    assert any(c["type"] == "short_term" for c in consequences)


@pytest.mark.asyncio
async def test_apply_consequences_immediate(consequence_service, mock_world_state_service, mock_region_service):
    """Test applying immediate consequences"""
    session_id = str(uuid4())
    consequences = [{
        "id": "cons_1",
        "type": "immediate",
        "trigger": "player_choice",
        "effects": [{
            "region_id": "mountain_monasteries",
            "changes": {"help_given": True}
        }],
        "visual_change": {
            "description": "Your assistance has been noticed",
            "visual_indicator": "help_marker"
        }
    }]
    
    mock_world_state_service.update_world_state = AsyncMock(return_value=MagicMock())
    mock_region_service.update_region_state = AsyncMock(return_value=MagicMock())
    
    result = await consequence_service.apply_consequences(session_id, consequences)
    
    assert result["applied_count"] > 0
    assert result["queued_count"] == 0
    mock_world_state_service.update_world_state.assert_called_once()
    mock_region_service.update_region_state.assert_called_once()

