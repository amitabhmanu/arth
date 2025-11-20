import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4
from datetime import datetime

from app.services.journal_service import JournalService
from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
from app.services.llm_service import LLMService
from app.models.journal import JournalEntry, ReflectionPrompt


@pytest.fixture
def mock_journal_repo():
    return AsyncMock(spec=JournalRepository)


@pytest.fixture
def mock_reflection_prompt_repo():
    return AsyncMock(spec=ReflectionPromptRepository)


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def journal_service(mock_journal_repo, mock_reflection_prompt_repo, mock_llm_service):
    return JournalService(mock_journal_repo, mock_reflection_prompt_repo, mock_llm_service)


@pytest.mark.asyncio
async def test_create_entry(journal_service, mock_journal_repo):
    """Test creating a player-written journal entry"""
    session_id = uuid4()
    entry_id = uuid4()
    
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        metadata={},
        tags=['test'],
        category='general',
        created_at=datetime.now()
    )
    
    mock_journal_repo.create_entry.return_value = mock_entry
    
    result = await journal_service.create_entry(
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        tags=['test'],
        category='general'
    )
    
    assert result['id'] == str(entry_id)
    assert result['entry_type'] == 'player'
    assert result['title'] == 'Test Entry'
    assert result['content'] == 'Test content'
    assert result['tags'] == ['test']
    assert result['category'] == 'general'
    mock_journal_repo.create_entry.assert_called_once()


@pytest.mark.asyncio
async def test_get_entries(journal_service, mock_journal_repo):
    """Test retrieving journal entries with filters"""
    session_id = uuid4()
    entry_id = uuid4()
    
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        entry_metadata={},
        tags=['test'],
        category='general',
        created_at=datetime.now()
    )
    
    mock_journal_repo.get_entries.return_value = [mock_entry]
    mock_journal_repo.count_entries.return_value = 1
    
    result = await journal_service.get_entries(
        session_id=session_id,
        entry_type='player',
        category='general'
    )
    
    assert len(result['entries']) == 1
    assert result['total'] == 1
    assert result['entries'][0]['id'] == str(entry_id)
    mock_journal_repo.get_entries.assert_called_once()
    mock_journal_repo.count_entries.assert_called_once()


@pytest.mark.asyncio
async def test_get_entry_by_id(journal_service, mock_journal_repo):
    """Test retrieving a single entry by ID"""
    session_id = uuid4()
    entry_id = uuid4()
    
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        metadata={},
        tags=[],
        category=None,
        created_at=datetime.now()
    )
    
    mock_journal_repo.get_entry.return_value = mock_entry
    
    result = await journal_service.get_entry(session_id, entry_id)
    
    assert result['id'] == str(entry_id)
    assert result['title'] == 'Test Entry'
    mock_journal_repo.get_entry.assert_called_once_with(entry_id)


@pytest.mark.asyncio
async def test_update_entry(journal_service, mock_journal_repo):
    """Test updating a journal entry"""
    session_id = uuid4()
    entry_id = uuid4()
    
    updated_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Updated Title',
        content='Updated content',
        entry_metadata={},
        tags=['updated'],
        category='reflection',
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    mock_journal_repo.get_entry.return_value = updated_entry
    mock_journal_repo.update_entry.return_value = updated_entry
    
    result = await journal_service.update_entry(
        session_id=session_id,
        entry_id=entry_id,
        title='Updated Title',
        content='Updated content',
        tags=['updated'],
        category='reflection'
    )
    
    assert result is not None
    assert result['title'] == 'Updated Title'
    assert result['content'] == 'Updated content'
    assert result['tags'] == ['updated']
    assert result['category'] == 'reflection'
    mock_journal_repo.get_entry.assert_called()
    mock_journal_repo.update_entry.assert_called_once()


@pytest.mark.asyncio
async def test_delete_entry(journal_service, mock_journal_repo):
    """Test deleting a journal entry"""
    session_id = uuid4()
    entry_id = uuid4()
    
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Test',
        content='Test',
        entry_metadata={},
        tags=[],
        category=None,
        created_at=datetime.now()
    )
    mock_journal_repo.get_entry.return_value = mock_entry
    mock_journal_repo.delete_entry.return_value = True
    
    result = await journal_service.delete_entry(session_id, entry_id)
    
    assert result is True
    mock_journal_repo.get_entry.assert_called_once_with(entry_id)
    mock_journal_repo.delete_entry.assert_called_once_with(entry_id)


@pytest.mark.asyncio
async def test_generate_auto_entry(journal_service, mock_journal_repo, mock_llm_service):
    """Test generating an auto journal entry"""
    session_id = uuid4()
    entry_id = uuid4()
    
    # Mock LLM response
    mock_llm_response = {
        'title': 'A conversation with marcus',
        'content': 'I had an interesting conversation today...',
        'tags': ['marcus', 'stoicism', 'reflection']
    }
    mock_llm_service.generate_journal_entry.return_value = mock_llm_response
    
    # Mock repository response
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='auto',
        title=mock_llm_response['title'],
        content=mock_llm_response['content'],
        entry_metadata={'trigger': 'dialogue_complete'},
        tags=mock_llm_response['tags'],
        category='dialogue',
        created_at=datetime.now()
    )
    mock_journal_repo.create_entry.return_value = mock_entry
    
    result = await journal_service.generate_auto_entry(
        session_id=session_id,
        trigger='dialogue_complete',
        context={'mentor_id': 'marcus', 'region_id': 'open_grasslands'}
    )
    
    assert result['entry_type'] == 'auto'
    assert result['title'] == mock_llm_response['title']
    assert result['content'] == mock_llm_response['content']
    assert result['tags'] == mock_llm_response['tags']
    mock_llm_service.generate_journal_entry.assert_called_once()
    mock_journal_repo.create_entry.assert_called_once()


@pytest.mark.asyncio
async def test_get_reflection_prompts(journal_service, mock_reflection_prompt_repo):
    """Test retrieving reflection prompts"""
    session_id = uuid4()
    prompt_id = uuid4()
    
    mock_prompt = ReflectionPrompt(
        id=prompt_id,
        journal_entry_id=None,
        session_id=session_id,
        prompt_text='What does this choice reveal about your values?',
        player_response=None,
        answered=False,
        created_at=datetime.now()
    )
    
    mock_reflection_prompt_repo.get_prompts.return_value = [mock_prompt]
    
    result = await journal_service.get_reflection_prompts(session_id)
    
    assert len(result['prompts']) == 1
    assert result['prompts'][0]['id'] == str(prompt_id)
    assert result['prompts'][0]['prompt_text'] == 'What does this choice reveal about your values?'
    mock_reflection_prompt_repo.get_prompts.assert_called_once()


@pytest.mark.asyncio
async def test_answer_reflection_prompt(journal_service, mock_reflection_prompt_repo):
    """Test answering a reflection prompt"""
    session_id = uuid4()
    prompt_id = uuid4()
    
    updated_prompt = ReflectionPrompt(
        id=prompt_id,
        journal_entry_id=None,
        session_id=session_id,
        prompt_text='What does this choice reveal about your values?',
        player_response='I value community and relationships.',
        answered=True,
        created_at=datetime.now(),
        answered_at=datetime.now()
    )
    
    # Mock get_prompt to return the prompt (for session_id check)
    mock_reflection_prompt_repo.get_prompt.return_value = updated_prompt
    mock_reflection_prompt_repo.answer_prompt.return_value = updated_prompt
    
    result = await journal_service.answer_reflection_prompt(
        session_id=session_id,
        prompt_id=prompt_id,
        player_response='I value community and relationships.'
    )
    
    assert result is not None
    assert result['answered'] is True
    assert result['player_response'] == 'I value community and relationships.'
    assert result['answered_at'] is not None
    mock_reflection_prompt_repo.get_prompt.assert_called_once_with(prompt_id)
    mock_reflection_prompt_repo.answer_prompt.assert_called_once()


@pytest.mark.asyncio
async def test_create_entry_with_metadata(journal_service, mock_journal_repo):
    """Test creating entry with metadata"""
    session_id = uuid4()
    entry_id = uuid4()
    
    metadata = {
        'mentor_id': 'marcus',
        'region_id': 'open_grasslands',
        'choice_id': 'choice_123'
    }
    
    mock_entry = JournalEntry(
        id=entry_id,
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        entry_metadata=metadata,
        tags=[],
        category=None,
        created_at=datetime.now()
    )
    
    mock_journal_repo.create_entry.return_value = mock_entry
    
    result = await journal_service.create_entry(
        session_id=session_id,
        entry_type='player',
        title='Test Entry',
        content='Test content',
        metadata=metadata
    )
    
    assert result['metadata'] == metadata
    call_args = mock_journal_repo.create_entry.call_args
    assert call_args[1]['metadata'] == metadata


@pytest.mark.asyncio
async def test_get_entries_with_pagination(journal_service, mock_journal_repo):
    """Test retrieving entries with pagination"""
    session_id = uuid4()
    
    mock_entries = [
        JournalEntry(
            id=uuid4(),
            session_id=session_id,
            entry_type='player',
            title=f'Entry {i}',
            content=f'Content {i}',
            metadata={},
            tags=[],
            category=None,
            created_at=datetime.now()
        )
        for i in range(5)
    ]
    
    mock_journal_repo.get_entries.return_value = mock_entries
    mock_journal_repo.count_entries.return_value = 10
    
    result = await journal_service.get_entries(
        session_id=session_id,
        limit=5,
        offset=0
    )
    
    assert len(result['entries']) == 5
    assert result['total'] == 10
    call_args = mock_journal_repo.get_entries.call_args
    assert call_args[1]['limit'] == 5
    assert call_args[1]['offset'] == 0


@pytest.mark.asyncio
async def test_get_entries_with_search(journal_service, mock_journal_repo):
    """Test retrieving entries with search query"""
    session_id = uuid4()
    
    mock_entry = JournalEntry(
        id=uuid4(),
        session_id=session_id,
        entry_type='player',
        title='Philosophy and Life',
        content='I learned about stoicism today',
        entry_metadata={},
        tags=[],
        category=None,
        created_at=datetime.now()
    )
    
    mock_journal_repo.get_entries.return_value = [mock_entry]
    mock_journal_repo.count_entries.return_value = 1
    
    result = await journal_service.get_entries(
        session_id=session_id,
        search_query='stoicism'
    )
    
    assert len(result['entries']) == 1
    call_args = mock_journal_repo.get_entries.call_args
    assert call_args[1]['search_query'] == 'stoicism'

