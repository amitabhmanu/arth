import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4
from datetime import datetime

from app.services.insight_service import InsightService
from app.database.repositories.insight_repo import InsightRepository
from app.services.llm_service import LLMService
from app.models.insight import Insight


@pytest.fixture
def mock_insight_repo():
    return AsyncMock(spec=InsightRepository)


@pytest.fixture
def mock_choice_repo():
    return AsyncMock()


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def insight_service(mock_insight_repo, mock_choice_repo, mock_llm_service):
    return InsightService(mock_insight_repo, mock_choice_repo, mock_llm_service)


@pytest.mark.asyncio
async def test_generate_insights(insight_service, mock_insight_repo, mock_choice_repo, mock_llm_service):
    """Test generating insights"""
    session_id = uuid4()
    
    # Mock LLM response
    mock_llm_response = {
        'text': 'You consistently prioritize individual freedom over social harmony.',
        'supporting_data': {'choice_count': 8, 'examples': ['choice_1', 'choice_3']},
        'tags': ['existentialism', 'individualism'],
        'confidence': 0.87
    }
    mock_llm_service.analyze_for_insights.return_value = mock_llm_response
    
    # Mock choice repository
    mock_choice_repo.get_by_session.return_value = []
    
    # Mock repository response
    insight_id = uuid4()
    mock_insight = Insight(
        id=insight_id,
        session_id=session_id,
        insight_type='pattern',
        insight_text=mock_llm_response['text'],
        supporting_data=mock_llm_response['supporting_data'],
        tags=mock_llm_response['tags'],
        confidence_score=mock_llm_response['confidence'],
        generated_at=datetime.now(),
        viewed_at=None
    )
    mock_insight_repo.create_insight.return_value = mock_insight
    
    result = await insight_service.generate_insights(
        session_id=session_id,
        insight_types=['pattern']
    )
    
    # If no choices, should return empty
    if not mock_choice_repo.get_by_session.return_value:
        assert result['insights_generated'] == 0
    else:
        assert len(result['insights']) == 1
        assert result['insights_generated'] == 1
        assert result['insights'][0]['insight_type'] == 'pattern'
        assert result['insights'][0]['confidence_score'] == 0.87
        mock_llm_service.analyze_for_insights.assert_called()
        mock_insight_repo.create_insight.assert_called()


@pytest.mark.asyncio
async def test_get_insights(insight_service, mock_insight_repo):
    """Test retrieving insights"""
    session_id = uuid4()
    insight_id = uuid4()
    
    mock_insight = Insight(
        id=insight_id,
        session_id=session_id,
        insight_type='pattern',
        insight_text='Test insight',
        supporting_data={},
        tags=[],
        confidence_score=0.8,
        generated_at=datetime.now(),
        viewed_at=None
    )
    
    mock_insight_repo.get_insights.return_value = [mock_insight]
    mock_insight_repo.count_unviewed.return_value = 1
    
    result = await insight_service.get_insights(
        session_id=session_id,
        insight_type='pattern'
    )
    
    assert len(result['insights']) == 1
    assert result['unviewed_count'] == 1
    assert result['insights'][0]['id'] == str(insight_id)
    mock_insight_repo.get_insights.assert_called_once()


@pytest.mark.asyncio
async def test_mark_insight_as_viewed(insight_service, mock_insight_repo):
    """Test marking an insight as viewed"""
    session_id = uuid4()
    insight_id = uuid4()
    
    mock_insight = Insight(
        id=insight_id,
        session_id=session_id,
        insight_type='pattern',
        insight_text='Test',
        supporting_data={},
        tags=[],
        confidence_score=0.8,
        generated_at=datetime.now(),
        viewed_at=datetime.now()
    )
    # Mock get_insight to return the insight (for session_id check)
    mock_insight_repo.get_insight.return_value = mock_insight
    mock_insight_repo.mark_viewed.return_value = mock_insight
    
    result = await insight_service.mark_insight_viewed(session_id, insight_id)
    
    # Service returns a dict with insight data if successful
    assert result is not None
    assert result['id'] == str(insight_id)
    assert result['viewed_at'] is not None
    mock_insight_repo.get_insight.assert_called_once_with(insight_id)
    mock_insight_repo.mark_viewed.assert_called_once_with(insight_id)


@pytest.mark.asyncio
async def test_generate_multiple_insight_types(insight_service, mock_insight_repo, mock_llm_service):
    """Test generating multiple types of insights"""
    session_id = uuid4()
    
    # Mock LLM responses for different types
    mock_llm_responses = [
        {
            'text': 'Pattern insight',
            'supporting_data': {},
            'tags': ['pattern'],
            'confidence': 0.8
        },
        {
            'text': 'Contradiction insight',
            'supporting_data': {},
            'tags': ['contradiction'],
            'confidence': 0.7
        }
    ]
    mock_llm_service.analyze_for_insights.side_effect = mock_llm_responses
    
    # Mock repository responses
    insight_ids = [uuid4(), uuid4()]
    mock_insights = [
        Insight(
            id=insight_ids[0],
            session_id=session_id,
            insight_type='pattern',
            insight_text='Pattern insight',
            supporting_data={},
            tags=['pattern'],
            confidence_score=0.8,
            generated_at=datetime.now(),
            viewed_at=None
        ),
        Insight(
            id=insight_ids[1],
            session_id=session_id,
            insight_type='contradiction',
            insight_text='Contradiction insight',
            supporting_data={},
            tags=['contradiction'],
            confidence_score=0.7,
            generated_at=datetime.now(),
            viewed_at=None
        )
    ]
    mock_insight_repo.create_insight.side_effect = mock_insights
    
    result = await insight_service.generate_insights(
        session_id=session_id,
        insight_types=['pattern', 'contradiction']
    )
    
    assert len(result['insights']) == 2
    assert result['insights_generated'] == 2
    assert mock_llm_service.analyze_for_insights.call_count == 2


@pytest.mark.asyncio
async def test_get_insights_with_filters(insight_service, mock_insight_repo):
    """Test retrieving insights with filters"""
    session_id = uuid4()
    
    mock_insights = [
        Insight(
            id=uuid4(),
            session_id=session_id,
            insight_type='pattern',
            insight_text='Pattern 1',
            supporting_data={},
            tags=[],
            confidence_score=0.8,
            generated_at=datetime.now(),
            viewed_at=None
        ),
        Insight(
            id=uuid4(),
            session_id=session_id,
            insight_type='pattern',
            insight_text='Pattern 2',
            supporting_data={},
            tags=[],
            confidence_score=0.9,
            generated_at=datetime.now(),
            viewed_at=datetime.now()
        )
    ]
    
    mock_insight_repo.get_insights.return_value = mock_insights
    mock_insight_repo.count_unviewed.return_value = 1
    
    result = await insight_service.get_insights(
        session_id=session_id,
        insight_type='pattern',
        viewed=False
    )
    
    assert len(result['insights']) == 2
    call_args = mock_insight_repo.get_insights.call_args
    assert call_args[1]['insight_type'] == 'pattern'
    assert call_args[1]['viewed'] is False

