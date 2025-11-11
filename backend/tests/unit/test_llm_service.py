import pytest
from unittest.mock import Mock, patch
from app.services.llm_service import LLMService


@pytest.mark.asyncio
async def test_generate_dialogue_with_fallback():
    """Test LLM service with fallback when API fails"""
    service = LLMService(api_key="test-key", cache_enabled=False)
    
    # Mock OpenAI client to raise an error
    with patch.object(service.client.chat.completions, 'create', side_effect=Exception("API Error")):
        response = await service.generate_dialogue(
            mentor_id="marcus",
            player_input="",
            context="first_meeting",
            conversation_history=[]
        )
        
        assert "mentor_message" in response
        assert "options" in response
        assert response["metadata"]["fallback"] is True


@pytest.mark.asyncio
async def test_cache_functionality():
    """Test that responses are cached"""
    service = LLMService(api_key="test-key", cache_enabled=True)
    
    # Mock successful API response
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = '{"mentor_message": "Hello", "options": []}'
    mock_response.usage.total_tokens = 100
    
    with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
        response1 = await service.generate_dialogue(
            mentor_id="marcus",
            player_input="Hi",
            context="test",
            conversation_history=[]
        )
        
        # Second call should use cache
        response2 = await service.generate_dialogue(
            mentor_id="marcus",
            player_input="Hi",
            context="test",
            conversation_history=[]
        )
        
        assert response2["metadata"]["cached"] is True

