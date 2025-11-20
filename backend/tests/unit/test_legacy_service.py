import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from app.services.legacy_service import LegacyService
from app.database.repositories.legacy_repo import LegacyRepository
from app.database.repositories.creation_repo import CreationRepository
from app.services.llm_service import LLMService


@pytest.fixture
def mock_legacy_repo():
    return AsyncMock(spec=LegacyRepository)


@pytest.fixture
def mock_creation_repo():
    return AsyncMock(spec=CreationRepository)


@pytest.fixture
def mock_llm_service():
    return AsyncMock(spec=LLMService)


@pytest.fixture
def legacy_service(mock_legacy_repo, mock_creation_repo, mock_llm_service):
    return LegacyService(
        legacy_repo=mock_legacy_repo,
        creation_repo=mock_creation_repo,
        llm_service=mock_llm_service
    )


class TestLegacyService:
    """Unit tests for LegacyService"""
    
    @pytest.mark.asyncio
    async def test_calculate_persistence_basic(self, legacy_service):
        """Test basic persistence calculation"""
        persistence = await legacy_service.calculate_persistence(
            legacy_type="creation",
            impact_data={"reach": 10, "depth": 5}
        )
        
        assert 0.0 <= persistence <= 1.0
        assert isinstance(persistence, float)
    
    @pytest.mark.asyncio
    async def test_calculate_persistence_with_creation(self, legacy_service, mock_creation_repo):
        """Test persistence calculation with creation reference"""
        creation_id = uuid4()
        mock_creation = MagicMock()
        mock_creation.impact_score = 0.75
        mock_creation.released = "released"
        
        mock_creation_repo.get_by_id = AsyncMock(return_value=mock_creation)
        
        persistence = await legacy_service.calculate_persistence(
            creation_id=creation_id,
            legacy_type="creation"
        )
        
        assert 0.0 <= persistence <= 1.0
        mock_creation_repo.get_by_id.assert_called_once_with(creation_id)
    
    @pytest.mark.asyncio
    async def test_create_legacy_item(self, legacy_service, mock_legacy_repo):
        """Test creating a legacy item"""
        session_id = uuid4()
        legacy_data = {
            "legacy_type": "creation",
            "title": "Test Legacy",
            "description": "Test description",
            "impact_data": {"reach": 10}
        }
        
        mock_legacy = MagicMock()
        mock_legacy.id = uuid4()
        mock_legacy.persistence_score = 0.5
        mock_legacy_repo.create = AsyncMock(return_value=mock_legacy)
        
        result = await legacy_service.create_legacy_item(
            session_id=session_id,
            **legacy_data
        )
        
        assert result is not None
        assert "id" in result
        mock_legacy_repo.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_simulate_mutation(self, legacy_service, mock_legacy_repo, mock_llm_service):
        """Test mutation simulation"""
        legacy_id = uuid4()
        time_passed_days = 30
        
        mock_legacy = MagicMock()
        mock_legacy.id = legacy_id
        mock_legacy.persistence_score = 0.6
        mock_legacy.mutation_history = []
        mock_legacy.impact_data = {"reach": 10}
        
        mock_legacy_repo.get_by_id = AsyncMock(return_value=mock_legacy)
        mock_llm_service.simulate_mutation = AsyncMock(return_value={
            "mutation": {"change": "interpretation_shift"},
            "new_persistence": 0.55
        })
        
        result = await legacy_service.simulate_mutation(
            legacy_id=legacy_id,
            time_passed_days=time_passed_days
        )
        
        assert "mutation" in result
        assert "new_persistence_score" in result
        mock_llm_service.simulate_mutation.assert_called_once()

