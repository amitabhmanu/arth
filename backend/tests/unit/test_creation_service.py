import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from app.services.creation_service import CreationService
from app.database.repositories.creation_repo import CreationRepository
from app.services.llm_service import LLMService


@pytest.fixture
def mock_creation_repo():
    return AsyncMock(spec=CreationRepository)


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def creation_service(mock_creation_repo, mock_llm_service):
    return CreationService(
        creation_repo=mock_creation_repo,
        llm_service=mock_llm_service
    )


class TestCreationService:
    """Unit tests for CreationService"""
    
    @pytest.mark.asyncio
    async def test_create_creation(self, creation_service, mock_creation_repo):
        """Test creating a creation"""
        session_id = uuid4()
        creation_data = {
            "creation_type": "art",
            "title": "Test Art",
            "description": "Test description",
            "content": {"medium": "painting"}
        }
        
        mock_creation = MagicMock()
        mock_creation.id = uuid4()
        mock_creation.impact_score = 0.0
        mock_creation.released = "draft"
        mock_creation_repo.create = AsyncMock(return_value=mock_creation)
        
        result = await creation_service.create_creation(
            session_id=session_id,
            **creation_data
        )
        
        assert result is not None
        assert "id" in result
        mock_creation_repo.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_calculate_impact(self, creation_service, mock_creation_repo, mock_llm_service):
        """Test impact calculation"""
        creation_id = uuid4()
        
        mock_creation = MagicMock()
        mock_creation.id = creation_id
        mock_creation.creation_type = "art"
        mock_creation.content = {"medium": "painting"}
        mock_creation.released = "released"
        
        mock_creation_repo.get_by_id = AsyncMock(return_value=mock_creation)
        mock_llm_service.analyze_creation_impact = AsyncMock(return_value={
            "impact_score": 0.75,
            "impact_analysis": "High emotional resonance"
        })
        
        result = await creation_service.calculate_impact(creation_id)
        
        assert "impact_score" in result
        assert result["impact_score"] > 0
        mock_llm_service.analyze_creation_impact.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_release_creation(self, creation_service, mock_creation_repo):
        """Test releasing a creation"""
        creation_id = uuid4()
        session_id = uuid4()
        
        mock_creation = MagicMock()
        mock_creation.id = creation_id
        mock_creation.released = "draft"
        mock_creation.session_id = session_id
        
        mock_creation_repo.get_by_id = AsyncMock(return_value=mock_creation)
        mock_creation_repo.update = AsyncMock(return_value=mock_creation)
        
        result = await creation_service.release_creation(
            session_id=session_id,
            creation_id=creation_id
        )
        
        assert result is not None
        assert result["released"] == "released"
        mock_creation_repo.update.assert_called_once()

