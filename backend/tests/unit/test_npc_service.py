import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from app.services.npc_service import NPCService
from app.database.repositories.npc_repo import NPCRepository
from app.services.llm_service import LLMService


@pytest.fixture
def mock_npc_repo():
    return AsyncMock(spec=NPCRepository)


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def npc_service(mock_npc_repo, mock_llm_service):
    return NPCService(
        npc_repo=mock_npc_repo,
        llm_service=mock_llm_service
    )


class TestNPCService:
    """Unit tests for NPCService"""
    
    @pytest.mark.asyncio
    async def test_create_npc(self, npc_service, mock_npc_repo):
        """Test creating an NPC"""
        session_id = uuid4()
        npc_data = {
            "npc_id": "merchant_1",
            "name": "Test Merchant",
            "npc_type": "merchant",
            "personality": {"trait": "friendly"}
        }
        
        mock_npc = MagicMock()
        mock_npc.id = uuid4()
        mock_npc_repo.create = AsyncMock(return_value=mock_npc)
        
        result = await npc_service.create_npc(
            session_id=session_id,
            **npc_data
        )
        
        assert result is not None
        assert "id" in result
        mock_npc_repo.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_simulate_npc_dialogue(self, npc_service, mock_npc_repo, mock_llm_service):
        """Test simulating NPC-to-NPC dialogue"""
        session_id = uuid4()
        npc1_id = uuid4()
        npc2_id = uuid4()
        
        mock_npc1 = MagicMock()
        mock_npc1.id = npc1_id
        mock_npc1.name = "NPC 1"
        mock_npc1.personality = {"trait": "friendly"}
        
        mock_npc2 = MagicMock()
        mock_npc2.id = npc2_id
        mock_npc2.name = "NPC 2"
        mock_npc2.personality = {"trait": "curious"}
        
        mock_npc_repo.get_by_id = AsyncMock(side_effect=[mock_npc1, mock_npc2])
        mock_llm_service.generate_npc_dialogue = AsyncMock(return_value={
            "dialogue": "Test dialogue between NPCs",
            "relationship_change": {"type": "positive"}
        })
        
        result = await npc_service.simulate_npc_dialogue(
            session_id=session_id,
            npc1_id=npc1_id,
            npc2_id=npc2_id
        )
        
        assert "dialogue" in result
        assert result["dialogue"] is not None
        mock_llm_service.generate_npc_dialogue.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_relationship_network(self, npc_service, mock_npc_repo):
        """Test getting relationship network"""
        session_id = uuid4()
        
        mock_npc1 = MagicMock()
        mock_npc1.id = uuid4()
        mock_npc1.name = "NPC 1"
        mock_npc1.npc_type = "merchant"
        
        mock_npc2 = MagicMock()
        mock_npc2.id = uuid4()
        mock_npc2.name = "NPC 2"
        mock_npc2.npc_type = "scholar"
        
        mock_npc_repo.get_all_by_session = AsyncMock(return_value=[mock_npc1, mock_npc2])
        
        result = await npc_service.get_relationship_network(session_id)
        
        assert "npcs" in result
        assert "relationships" in result
        assert len(result["npcs"]) == 2

