import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID, uuid4

from app.services.reasoning_service import ReasoningService
from app.services.llm_service import LLMService


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def reasoning_service(mock_llm_service):
    return ReasoningService(mock_llm_service)


@pytest.mark.asyncio
async def test_analyze_reasoning(reasoning_service, mock_llm_service):
    """Test analyzing free-text reasoning"""
    session_id = uuid4()
    
    reasoning_text = "I chose this because I believe that individual freedom is more important than social harmony, even if it causes conflict."
    
    # Mock LLM response
    mock_llm_response = {
        'philosophical_frameworks': [
            {
                'framework': 'existentialism',
                'confidence': 0.85,
                'indicators': ['individual freedom', 'authentic choice']
            }
        ],
        'reasoning_quality': {
            'score': 0.75,
            'strengths': ['clear values', 'thoughtful'],
            'weaknesses': ['could consider others more']
        },
        'alignment_with_choice': 0.80,
        'contradictions': [],
        'suggestions': 'Consider how your choice affects others.'
    }
    mock_llm_service.analyze_reasoning.return_value = mock_llm_response
    
    result = await reasoning_service.analyze_reasoning(
        session_id=session_id,
        reasoning_text=reasoning_text,
        choice_id='choice_123',
        choice_text='Prioritize individual freedom'
    )
    
    assert result['philosophical_frameworks'] == mock_llm_response['philosophical_frameworks']
    assert result['reasoning_quality']['score'] == 0.75
    assert result['alignment_with_choice'] == 0.80
    assert len(result['contradictions']) == 0
    mock_llm_service.analyze_reasoning.assert_called_once()


@pytest.mark.asyncio
async def test_analyze_reasoning_with_contradictions(reasoning_service, mock_llm_service):
    """Test analyzing reasoning that contains contradictions"""
    session_id = uuid4()
    
    reasoning_text = "I value community but also prioritize my own needs above all."
    
    mock_llm_response = {
        'philosophical_frameworks': [
            {
                'framework': 'confucianism',
                'confidence': 0.6,
                'indicators': ['community', 'relationships']
            },
            {
                'framework': 'existentialism',
                'confidence': 0.5,
                'indicators': ['individual needs', 'self-priority']
            }
        ],
        'reasoning_quality': {
            'score': 0.6,
            'strengths': ['acknowledges both perspectives'],
            'weaknesses': ['unclear priority', 'potential contradiction']
        },
        'alignment_with_choice': 0.65,
        'contradictions': ['Community values vs individual priority'],
        'suggestions': 'Consider how to balance community and individual needs.'
    }
    mock_llm_service.analyze_reasoning.return_value = mock_llm_response
    
    result = await reasoning_service.analyze_reasoning(
        session_id=session_id,
        reasoning_text=reasoning_text
    )
    
    assert len(result['philosophical_frameworks']) == 2
    assert len(result['contradictions']) > 0
    assert 'contradiction' in result['contradictions'][0].lower() or 'community' in result['contradictions'][0].lower()


@pytest.mark.asyncio
async def test_analyze_reasoning_without_choice_context(reasoning_service, mock_llm_service):
    """Test analyzing reasoning without choice context"""
    session_id = uuid4()
    
    reasoning_text = "I believe in helping others without expecting anything in return."
    
    mock_llm_response = {
        'philosophical_frameworks': [
            {
                'framework': 'buddhism',
                'confidence': 0.9,
                'indicators': ['compassion', 'non-attachment', 'helping others']
            }
        ],
        'reasoning_quality': {
            'score': 0.85,
            'strengths': ['clear values', 'compassionate'],
            'weaknesses': []
        },
        'alignment_with_choice': 0.0,  # No choice to align with
        'contradictions': [],
        'suggestions': ''
    }
    mock_llm_service.analyze_reasoning.return_value = mock_llm_response
    
    result = await reasoning_service.analyze_reasoning(
        session_id=session_id,
        reasoning_text=reasoning_text
    )
    
    assert result['philosophical_frameworks'][0]['framework'] == 'buddhism'
    assert result['reasoning_quality']['score'] == 0.85
    mock_llm_service.analyze_reasoning.assert_called_once_with(
        reasoning_text=reasoning_text,
        choice_id=None,
        choice_text=None
    )

