import pytest
from app.services.questline_service import QuestlineService


@pytest.fixture
def questline_service():
    return QuestlineService()


class TestQuestlineService:
    """Unit tests for QuestlineService"""
    
    def test_get_available_questlines(self, questline_service):
        """Test getting available questlines for a mentor"""
        mentor_id = "marcus"
        relationship_level = 2
        
        questlines = questline_service.get_available_questlines(
            mentor_id=mentor_id,
            relationship_level=relationship_level
        )
        
        assert isinstance(questlines, list)
        # All returned questlines should be available at this level
        for ql in questlines:
            required_level = ql.get("relationship_level_required", 1)
            assert required_level <= relationship_level
    
    def test_get_beat(self, questline_service):
        """Test getting a questline beat"""
        questline_id = "stoic_path"
        beat_id = "stoic_path_1"
        
        beat = questline_service.get_beat(questline_id, beat_id)
        
        if beat:
            assert beat.get("id") == beat_id
            assert "sequence" in beat
    
    def test_get_regional_questlines(self, questline_service):
        """Test getting regional questlines"""
        region_id = "ancient_libraries"
        
        questlines = questline_service.get_regional_questlines(region_id)
        
        assert isinstance(questlines, list)
    
    def test_get_regional_questlines_all(self, questline_service):
        """Test getting all regional questlines"""
        questlines = questline_service.get_regional_questlines()
        
        assert isinstance(questlines, list)
    
    def test_get_multi_mentor_questlines(self, questline_service):
        """Test getting multi-mentor questlines"""
        questlines = questline_service.get_multi_mentor_questlines()
        
        assert isinstance(questlines, list)
    
    def test_get_multi_mentor_beat(self, questline_service):
        """Test getting a multi-mentor questline beat"""
        questline_id = "the_great_synthesis"
        beat_id = "synthesis_intro"
        
        beat = questline_service.get_multi_mentor_beat(questline_id, beat_id)
        
        if beat:
            assert beat.get("id") == beat_id

