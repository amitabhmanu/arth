import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4
from datetime import datetime

from app.services.investigation_service import InvestigationService
from app.database.repositories.investigation_repo import InvestigationRepository
from app.database.repositories.relationship_repo import RelationshipRepository


@pytest.fixture
def mock_investigation_repo():
    return AsyncMock(spec=InvestigationRepository)


@pytest.fixture
def mock_relationship_repo():
    return AsyncMock(spec=RelationshipRepository)


@pytest.fixture
def mock_journal_service():
    return AsyncMock()


@pytest.fixture
def investigation_service(mock_investigation_repo, mock_relationship_repo, mock_journal_service):
    service = InvestigationService(
        session=AsyncMock(),
        relationship_repo=mock_relationship_repo,
        journal_service=mock_journal_service
    )
    service.investigation_repo = mock_investigation_repo
    # Mock the investigations cache
    service._investigations_cache = {
        "ship_of_theseus": {
            "investigation_id": "ship_of_theseus",
            "title": "The Ship of Theseus",
            "category": "paradox",
            "challenge_type": "paradox",
            "description": "A classic identity paradox",
            "discovery_trigger": {
                "region": "stoic_plains",
                "observation_keywords": ["ship", "change", "identity"]
            },
            "stages": [
                {
                    "stage": 1,
                    "situation": "You encounter a ship...",
                    "questions": ["What makes a ship the same ship?"],
                    "mentor_perspectives": {
                        "marcus": "The ship is what it is, regardless of parts."
                    }
                }
            ]
        },
        "trolley_problem": {
            "investigation_id": "trolley_problem",
            "title": "The Trolley Problem",
            "category": "ethical_dilemma",
            "challenge_type": "ethical_dilemma",
            "description": "A moral dilemma",
            "discovery_trigger": {
                "region": "ethical_plains",  # Different region
                "observation_keywords": ["trolley", "choice", "moral"]
            },
            "stages": [
                {
                    "stage": 1,
                    "situation": "A trolley is heading towards...",
                    "questions": ["What is the right choice?"],
                    "mentor_perspectives": {
                        "marcus": "Virtue guides all choices."
                    }
                }
            ]
        }
    }
    return service


@pytest.mark.asyncio
async def test_get_investigation_definition(investigation_service):
    """Test getting an investigation definition"""
    definition = investigation_service.get_investigation_definition("ship_of_theseus")
    
    assert definition is not None
    assert definition["investigation_id"] == "ship_of_theseus"
    assert definition["title"] == "The Ship of Theseus"
    
    # Test non-existent investigation
    definition = investigation_service.get_investigation_definition("nonexistent")
    assert definition is None


@pytest.mark.asyncio
async def test_check_discovery_triggers_region_match(investigation_service, mock_investigation_repo):
    """Test discovery trigger checking with region match"""
    session_id = uuid4()
    
    # Mock discovered investigations (empty)
    mock_investigation_repo.get_investigations.return_value = []
    
    discoverable = await investigation_service.check_discovery_triggers(
        session_id=session_id,
        region="stoic_plains"
    )
    
    assert len(discoverable) == 1
    assert discoverable[0]["investigation_id"] == "ship_of_theseus"
    mock_investigation_repo.get_investigations.assert_called_once()


@pytest.mark.asyncio
async def test_check_discovery_triggers_observation_keywords(investigation_service, mock_investigation_repo):
    """Test discovery trigger checking with observation keywords"""
    session_id = uuid4()
    
    mock_investigation_repo.get_investigations.return_value = []
    
    discoverable = await investigation_service.check_discovery_triggers(
        session_id=session_id,
        observations=["trolley", "moral", "choice"]
    )
    
    assert len(discoverable) == 1
    assert discoverable[0]["investigation_id"] == "trolley_problem"


@pytest.mark.asyncio
async def test_check_discovery_triggers_already_discovered(investigation_service, mock_investigation_repo):
    """Test that already discovered investigations are not returned"""
    session_id = uuid4()
    
    # Mock discovered investigation
    from app.models.philosophical_investigation import PhilosophicalInvestigation
    discovered_inv = MagicMock()
    discovered_inv.investigation_id = "ship_of_theseus"
    mock_investigation_repo.get_investigations.return_value = [discovered_inv]
    
    discoverable = await investigation_service.check_discovery_triggers(
        session_id=session_id,
        region="stoic_plains"
    )
    
    assert len(discoverable) == 0


@pytest.mark.asyncio
async def test_discover_investigation(investigation_service, mock_investigation_repo, mock_journal_service):
    """Test discovering an investigation"""
    session_id = uuid4()
    investigation_id = "ship_of_theseus"
    
    # Mock that investigation doesn't exist yet
    mock_investigation_repo.get_investigation_by_session_and_id.return_value = None
    
    # Mock created investigation
    created_inv = MagicMock()
    created_inv.id = uuid4()
    created_inv.session_id = session_id
    created_inv.investigation_id = investigation_id
    created_inv.current_stage = 1
    created_inv.investigation_metadata = {
        "title": "The Ship of Theseus",
        "category": "paradox",
        "challenge_type": "paradox"
    }
    created_inv.discovered_at = datetime.now()
    created_inv.completed_at = None
    created_inv.progress_stages = []
    
    mock_investigation_repo.create_investigation.return_value = created_inv
    
    result = await investigation_service.discover_investigation(
        session_id=session_id,
        investigation_id=investigation_id
    )
    
    assert result is not None
    assert result["investigation_id"] == investigation_id
    mock_investigation_repo.create_investigation.assert_called_once()
    # Check that journal entry was generated
    mock_journal_service.generate_auto_entry.assert_called_once()


@pytest.mark.asyncio
async def test_get_available_investigations(investigation_service, mock_investigation_repo):
    """Test getting available investigations"""
    session_id = uuid4()
    
    mock_investigation_repo.get_investigations.return_value = []
    
    available = await investigation_service.get_available_investigations(
        session_id=session_id,
        region="stoic_plains"
    )
    
    assert len(available) > 0
    assert any(inv["investigation_id"] == "ship_of_theseus" for inv in available)


@pytest.mark.asyncio
async def test_get_discovered_investigations(investigation_service, mock_investigation_repo):
    """Test getting discovered investigations"""
    session_id = uuid4()
    
    # Mock discovered investigation
    discovered_inv = MagicMock()
    discovered_inv.id = uuid4()
    discovered_inv.session_id = session_id
    discovered_inv.investigation_id = "ship_of_theseus"
    discovered_inv.current_stage = 1
    discovered_inv.investigation_metadata = {
        "title": "The Ship of Theseus",
        "category": "paradox",
        "challenge_type": "paradox"
    }
    discovered_inv.discovered_at = datetime.now()
    discovered_inv.completed_at = None
    discovered_inv.progress_stages = []
    
    mock_investigation_repo.get_investigations.return_value = [discovered_inv]
    
    discovered = await investigation_service.get_discovered_investigations(
        session_id=session_id,
        completed=False
    )
    
    assert len(discovered) == 1
    assert discovered[0]["investigation_id"] == "ship_of_theseus"


@pytest.mark.asyncio
async def test_progress_investigation(investigation_service, mock_investigation_repo):
    """Test progressing an investigation"""
    session_id = uuid4()
    investigation_id = "ship_of_theseus"
    
    # Mock existing investigation
    existing_inv = MagicMock()
    existing_inv.id = uuid4()
    existing_inv.session_id = session_id
    existing_inv.investigation_id = investigation_id
    existing_inv.current_stage = 1
    existing_inv.investigation_metadata = {
        "title": "The Ship of Theseus",
        "category": "paradox",
        "challenge_type": "paradox"
    }
    existing_inv.discovered_at = datetime.now()
    existing_inv.completed_at = None
    existing_inv.progress_stages = []
    
    # Mock updated investigation (stage 2) - this is what gets returned after refresh
    updated_inv = MagicMock()
    updated_inv.id = existing_inv.id
    updated_inv.session_id = session_id
    updated_inv.investigation_id = investigation_id
    updated_inv.current_stage = 2
    updated_inv.investigation_metadata = existing_inv.investigation_metadata
    updated_inv.discovered_at = existing_inv.discovered_at
    updated_inv.completed_at = None
    updated_inv.progress_stages = []
    
    # First call returns existing, second call (after update) returns updated
    mock_investigation_repo.get_investigation_by_session_and_id.side_effect = [
        existing_inv,
        updated_inv
    ]
    
    # Mock progress operations
    mock_investigation_repo.get_progress.return_value = []
    mock_investigation_repo.create_progress.return_value = None
    
    result = await investigation_service.progress_investigation(
        session_id=session_id,
        investigation_id=investigation_id,
        stage=1,
        player_response="My response",
        mentor_perspectives_viewed=["marcus"]
    )
    
    assert result is not None
    assert result["current_stage"] == 2
    # Should be called twice - once to get existing, once after update
    assert mock_investigation_repo.update_investigation.call_count >= 1


@pytest.mark.asyncio
async def test_get_mentor_perspectives(investigation_service, mock_investigation_repo):
    """Test getting mentor perspectives for a stage"""
    investigation_id = "ship_of_theseus"
    
    perspectives = await investigation_service.get_mentor_perspectives(
        investigation_id=investigation_id,
        stage=1
    )
    
    assert perspectives is not None
    assert "marcus" in perspectives
    assert isinstance(perspectives["marcus"], str)

