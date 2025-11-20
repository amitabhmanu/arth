import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4
from datetime import datetime
import json
import io

from app.services.synthesis_service import SynthesisService
from app.database.repositories.synthesis_repo import SynthesisRepository
from app.services.llm_service import LLMService
from app.models.synthesis import SynthesisCrisis


@pytest.fixture
def mock_synthesis_repo():
    return AsyncMock(spec=SynthesisRepository)


@pytest.fixture
def mock_relationship_repo():
    return AsyncMock()


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def synthesis_service(mock_synthesis_repo, mock_relationship_repo, mock_llm_service):
    return SynthesisService(mock_synthesis_repo, mock_relationship_repo, mock_llm_service)


@pytest.mark.asyncio
async def test_check_crisis_trigger(synthesis_service, mock_synthesis_repo, mock_relationship_repo, mock_llm_service):
    """Test checking if a synthesis crisis should be triggered"""
    session_id = uuid4()
    
    # Mock relationship repository - use MagicMock objects instead of actual Relationship models
    mock_relationships = [
        MagicMock(
            mentor_id='marcus',
            relationship_level=3,
            understanding_level=70,
            trust_level=70
        ),
        MagicMock(
            mentor_id='lin',
            relationship_level=3,
            understanding_level=65,
            trust_level=65
        )
    ]
    mock_relationship_repo.get_all.return_value = mock_relationships
    
    # Mock no existing crisis
    mock_synthesis_repo.get_active_crisis.return_value = None
    
    # Mock LLM response for crisis generation
    mock_llm_response = {
        'crisis_state': {
            'situation': 'A village needs immediate help, but you\'ve made a promise to meet a mentor at a specific time.'
        },
        'conflicting_philosophies': [
            {
                'philosophy': 'stoicism',
                'mentor_id': 'marcus',
                'position': 'Keep your promises, maintain integrity.'
            },
            {
                'philosophy': 'confucianism',
                'mentor_id': 'lin',
                'position': 'Duty to community comes first.'
            }
        ]
    }
    mock_llm_service.generate_synthesis_crisis.return_value = mock_llm_response
    
    # Mock repository response
    crisis_id = uuid4()
    mock_crisis = SynthesisCrisis(
        id=crisis_id,
        session_id=session_id,
        crisis_id='conflicting_duties',
        crisis_type='duty_conflict',
        crisis_state=mock_llm_response['crisis_state'],
        conflicting_philosophies=mock_llm_response['conflicting_philosophies'],
        player_resolution=None,
        triggered_at=datetime.now(),
        resolved_at=None
    )
    mock_synthesis_repo.create_crisis.return_value = mock_crisis
    
    result = await synthesis_service.check_crisis_trigger(session_id=session_id)
    
    assert result is not None
    assert result['should_trigger'] is True
    assert 'crisis_id' in result
    mock_llm_service.generate_synthesis_crisis.assert_called()
    mock_synthesis_repo.create_crisis.assert_called()


@pytest.mark.asyncio
async def test_check_paradox_crisis_trigger(synthesis_service, mock_synthesis_repo, mock_relationship_repo):
    """Test checking if a paradox-based synthesis crisis should be triggered"""
    session_id = uuid4()
    
    # Mock high-level relationships
    mock_relationships = [
        MagicMock(
            mentor_id='marcus',
            relationship_level=3,
            understanding_level=70,
            trust_level=70
        ),
        MagicMock(
            mentor_id='sage',
            relationship_level=3,
            understanding_level=65,
            trust_level=65
        )
    ]
    mock_relationship_repo.get_all.return_value = mock_relationships
    
    # Mock no existing crisis
    mock_synthesis_repo.get_active_crisis.return_value = None
    
    # Mock paradox crisis file (simulate file exists)
    mock_crisis_def = {
        "crisis_id": "paradox_of_choice",
        "situation": "You face a paradox of choice...",
        "description": "A philosophical crisis",
        "trigger_conditions": {
            "relationship_levels": {
                "any_mentor": ">= 3"
            }
        },
        "conflicting_philosophies": [
            {
                "philosophy": "stoicism",
                "mentor_id": "marcus",
                "position": "Accept what is."
            }
        ]
    }
    
    # Mock crisis creation
    crisis_id = uuid4()
    mock_crisis = SynthesisCrisis(
        id=crisis_id,
        session_id=session_id,
        crisis_id='paradox_of_choice',
        crisis_type='paradoxical_dilemma',
        crisis_state={
            "situation": mock_crisis_def["situation"],
            "description": mock_crisis_def["description"]
        },
        conflicting_philosophies=mock_crisis_def["conflicting_philosophies"],
        player_resolution=None,
        triggered_at=datetime.now(),
        resolved_at=None
    )
    mock_synthesis_repo.create_crisis.return_value = mock_crisis
    
    # Mock file system access
    with patch('pathlib.Path.exists', return_value=True):
        with patch('builtins.open', create=True) as mock_open:
            mock_open.return_value.__enter__.return_value = io.StringIO(json.dumps(mock_crisis_def))
            
            result = await synthesis_service.check_paradox_crisis_trigger(
                session_id=session_id,
                investigation_id="ship_of_theseus"
            )
            
            # May or may not trigger depending on file existence
            assert result is not None
            assert 'should_trigger' in result


@pytest.mark.asyncio
async def test_check_paradox_crisis_trigger_insufficient_relationships(synthesis_service, mock_relationship_repo):
    """Test that paradox crisis doesn't trigger with insufficient relationships"""
    session_id = uuid4()
    
    # Mock low-level relationships
    mock_relationships = [
        MagicMock(
            mentor_id='marcus',
            relationship_level=2,  # Below threshold
            understanding_level=50,
            trust_level=50
        )
    ]
    mock_relationship_repo.get_all.return_value = mock_relationships
    
    result = await synthesis_service.check_paradox_crisis_trigger(session_id=session_id)
    
    assert result is not None
    assert result['should_trigger'] is False
    assert 'reason' in result
    assert 'Not enough high-level relationships' in result['reason']


@pytest.mark.asyncio
async def test_resolve_crisis(synthesis_service, mock_synthesis_repo, mock_llm_service):
    """Test resolving a synthesis crisis"""
    session_id = uuid4()
    crisis_id = uuid4()
    
    # Mock existing crisis
    existing_crisis = SynthesisCrisis(
        id=crisis_id,
        session_id=session_id,
        crisis_id='conflicting_duties',
        crisis_type='duty_conflict',
        crisis_state={'situation': 'Test situation'},
        conflicting_philosophies=[
            {
                'philosophy': 'stoicism',
                'mentor_id': 'marcus',
                'position': 'Keep promises'
            },
            {
                'philosophy': 'confucianism',
                'mentor_id': 'lin',
                'position': 'Community first'
            }
        ],
        player_resolution=None,
        triggered_at=datetime.now(),
        resolved_at=None
    )
    
    mock_synthesis_repo.get_crisis.return_value = existing_crisis
    
    # Mock LLM evaluation
    mock_evaluation = {
        'score': 85,
        'evaluation': 'Your resolution effectively integrates both perspectives.'
    }
    mock_llm_service.evaluate_synthesis_quality.return_value = mock_evaluation
    
    # Mock repository update
    resolved_crisis = SynthesisCrisis(
        id=crisis_id,
        session_id=session_id,
        crisis_id='conflicting_duties',
        crisis_type='duty_conflict',
        crisis_state=existing_crisis.crisis_state,
        conflicting_philosophies=existing_crisis.conflicting_philosophies,
        player_resolution={
            'choice': 'Help village and explain to mentor',
            'reasoning': 'I will help the village and communicate with the mentor.',
            'synthesis_approach': 'integrative',
            'synthesis_score': 85,
            'evaluation': mock_evaluation['evaluation']
        },
        triggered_at=existing_crisis.triggered_at,
        resolved_at=datetime.now()
    )
    mock_synthesis_repo.resolve_crisis.return_value = resolved_crisis
    
    result = await synthesis_service.resolve_crisis(
        session_id=session_id,
        crisis_id=crisis_id,
        choice='Help village and explain to mentor',
        reasoning='I will help the village and communicate with the mentor.',
        synthesis_approach='integrative'
    )
    
    assert result['success'] is True
    assert result['synthesis_score'] == 85
    assert result['evaluation'] == mock_evaluation['evaluation']
    mock_llm_service.evaluate_synthesis_quality.assert_called_once()
    mock_synthesis_repo.resolve_crisis.assert_called_once()


@pytest.mark.asyncio
async def test_get_active_crises(synthesis_service, mock_synthesis_repo):
    """Test retrieving active crises"""
    session_id = uuid4()
    
    mock_crises = [
        SynthesisCrisis(
            id=uuid4(),
            session_id=session_id,
            crisis_id='conflicting_duties',
            crisis_type='duty_conflict',
            crisis_state={'situation': 'Test'},
            conflicting_philosophies=[],
            player_resolution=None,
            triggered_at=datetime.now(),
            resolved_at=None
        )
    ]
    
    mock_synthesis_repo.get_crises.return_value = mock_crises
    
    result = await synthesis_service.get_crises(session_id, resolved=False)
    
    assert len(result['crises']) == 1
    assert result['crises'][0]['crisis_id'] == 'conflicting_duties'
    mock_synthesis_repo.get_crises.assert_called_once()


@pytest.mark.asyncio
async def test_get_resolved_crises(synthesis_service, mock_synthesis_repo):
    """Test retrieving resolved crises"""
    session_id = uuid4()
    
    mock_crises = [
        SynthesisCrisis(
            id=uuid4(),
            session_id=session_id,
            crisis_id='conflicting_duties',
            crisis_type='duty_conflict',
            crisis_state={'situation': 'Test'},
            conflicting_philosophies=[],
            player_resolution={
                'choice': 'Test',
                'reasoning': 'Test',
                'synthesis_approach': 'integrative',
                'synthesis_score': 85
            },
            triggered_at=datetime.now(),
            resolved_at=datetime.now()
        )
    ]
    
    mock_synthesis_repo.get_crises.return_value = mock_crises
    
    result = await synthesis_service.get_crises(session_id, resolved=True)
    
    assert len(result['crises']) == 1
    assert result['crises'][0]['player_resolution'] is not None
    assert result['crises'][0]['resolved_at'] is not None
    mock_synthesis_repo.get_crises.assert_called_once()

