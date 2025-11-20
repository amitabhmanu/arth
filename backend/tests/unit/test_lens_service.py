import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from app.services.lens_service import LensService
from app.database.repositories.session_repo import SessionRepository


@pytest.fixture
def mock_session_repo():
    return AsyncMock(spec=SessionRepository)


@pytest.fixture
def lens_service(mock_session_repo):
    return LensService(session_repo=mock_session_repo)


class TestLensService:
    """Unit tests for LensService"""
    
    @pytest.mark.asyncio
    async def test_get_active_lens_default(self, lens_service, mock_session_repo):
        """Test getting default active lens"""
        session_id = uuid4()
        
        mock_session = MagicMock()
        mock_session.game_state = {}
        mock_session_repo.get_by_id = AsyncMock(return_value=mock_session)
        
        lens = await lens_service.get_active_lens(session_id)
        
        assert lens == "neutral"
    
    @pytest.mark.asyncio
    async def test_set_active_lens(self, lens_service, mock_session_repo):
        """Test setting active lens"""
        session_id = uuid4()
        new_lens = "stoicism"
        
        mock_session = MagicMock()
        mock_session.game_state = {}
        mock_session_repo.get_by_id = AsyncMock(return_value=mock_session)
        mock_session_repo.update = AsyncMock()
        
        result = await lens_service.set_active_lens(session_id, new_lens)
        
        assert result["active_lens"] == new_lens
        assert "lens_info" in result
        mock_session_repo.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_set_invalid_lens(self, lens_service):
        """Test setting invalid lens raises error"""
        session_id = uuid4()
        
        with pytest.raises(ValueError):
            await lens_service.set_active_lens(session_id, "invalid_lens")
    
    def test_apply_lens_to_dialogue_options(self, lens_service):
        """Test applying lens filtering to dialogue options"""
        options = [
            {"id": "1", "text": "Option 1"},
            {"id": "2", "text": "Option 2"}
        ]
        
        filtered = lens_service.apply_lens_to_dialogue_options(options, "stoicism")
        
        assert len(filtered) == len(options)
        assert all("lens_descriptions" in opt for opt in filtered)
    
    def test_apply_lens_to_dialogue_options_neutral(self, lens_service):
        """Test that neutral lens doesn't filter"""
        options = [
            {"id": "1", "text": "Option 1"},
            {"id": "2", "text": "Option 2"}
        ]
        
        filtered = lens_service.apply_lens_to_dialogue_options(options, "neutral")
        
        assert filtered == options
    
    def test_get_lens_info_all(self, lens_service):
        """Test getting info for all lenses"""
        info = lens_service.get_lens_info()
        
        assert "available_lenses" in info
        assert len(info["available_lenses"]) > 0
    
    def test_get_lens_info_specific(self, lens_service):
        """Test getting info for specific lens"""
        info = lens_service.get_lens_info("stoicism")
        
        assert info["lens"] == "stoicism"
        assert "name" in info
        assert "description" in info

