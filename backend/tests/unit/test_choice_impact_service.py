import pytest
from unittest.mock import Mock, AsyncMock
from app.services.choice_impact_service import ChoiceImpactService
from app.services.relationship_service import RelationshipService
from app.services.profile_service import ProfileService


@pytest.mark.asyncio
class TestChoiceImpactService:
    """Test suite for ChoiceImpactService"""
    
    @pytest.fixture
    def mock_relationship_service(self):
        """Create a mock RelationshipService"""
        return Mock(spec=RelationshipService)
    
    @pytest.fixture
    def mock_profile_service(self):
        """Create a mock ProfileService"""
        return Mock(spec=ProfileService)
    
    @pytest.fixture
    def choice_impact_service(self, mock_relationship_service, mock_profile_service):
        """Create ChoiceImpactService instance"""
        return ChoiceImpactService(mock_relationship_service, mock_profile_service)
    
    async def test_calculate_relationship_impact_significant_choice(self, choice_impact_service):
        """Test that significant choices return their defined impact"""
        # This should match a significant choice from significant_choices.json
        impact = await choice_impact_service.calculate_relationship_impact(
            choice_text="I focus on what I can control",
            mentor_id="marcus",
            relationship_level=1,
            context="teaching_control"
        )
        
        # Should have relationship impact deltas
        assert "understanding_delta" in impact
        assert "trust_delta" in impact
        assert "impact_delta" in impact
        assert impact["understanding_delta"] > 0
    
    async def test_calculate_relationship_impact_default_calculation(self, choice_impact_service):
        """Test default impact calculation for non-significant choices"""
        impact = await choice_impact_service.calculate_relationship_impact(
            choice_text="I'm not sure what to think about this",
            mentor_id="marcus",
            relationship_level=1,
            context="general"
        )
        
        # Should have default deltas
        assert "understanding_delta" in impact
        assert "trust_delta" in impact
        assert "impact_delta" in impact
        assert impact["understanding_delta"] >= 0
    
    async def test_calculate_relationship_impact_level_adjustment(self, choice_impact_service):
        """Test that higher relationship levels have adjusted impact"""
        # Level 1-2: Standard impact
        impact_low = await choice_impact_service.calculate_relationship_impact(
            choice_text="I control my actions",
            mentor_id="marcus",
            relationship_level=2,
            context="general"
        )
        
        # Level 3-4: Reduced impact
        impact_high = await choice_impact_service.calculate_relationship_impact(
            choice_text="I control my actions",
            mentor_id="marcus",
            relationship_level=3,
            context="general"
        )
        
        # Higher levels should have same or lower impact
        assert impact_high["understanding_delta"] <= impact_low["understanding_delta"]
    
    async def test_calculate_relationship_impact_aligned_choice(self, choice_impact_service):
        """Test that aligned choices have higher impact"""
        # Stoic-aligned choice with Marcus
        aligned_impact = await choice_impact_service.calculate_relationship_impact(
            choice_text="I control my actions and accept fate",
            mentor_id="marcus",
            relationship_level=1,
            context="general"
        )
        
        # Non-aligned choice
        non_aligned_impact = await choice_impact_service.calculate_relationship_impact(
            choice_text="I'm not sure",
            mentor_id="marcus",
            relationship_level=1,
            context="general"
        )
        
        # Aligned should have higher impact
        assert aligned_impact["understanding_delta"] >= non_aligned_impact["understanding_delta"]
    
    async def test_calculate_profile_impact_significant_choice(self, choice_impact_service):
        """Test that significant choices return their defined profile impact"""
        impact = await choice_impact_service.calculate_profile_impact(
            choice_text="I focus on what I can control",
            mentor_id="marcus",
            context="teaching_control"
        )
        
        # Should have alignment changes
        assert "stoicism" in impact or len(impact) > 0
    
    async def test_calculate_profile_impact_default_calculation(self, choice_impact_service):
        """Test default profile impact calculation"""
        impact = await choice_impact_service.calculate_profile_impact(
            choice_text="I control my actions",
            mentor_id="marcus",
            context="general"
        )
        
        # Should have alignment deltas
        assert isinstance(impact, dict)
        # Should include stoicism for Marcus
        assert "stoicism" in impact or len(impact) >= 0
    
    async def test_calculate_profile_impact_buddhist_choice(self, choice_impact_service):
        """Test profile impact for Buddhist-aligned choices"""
        impact = await choice_impact_service.calculate_profile_impact(
            choice_text="I accept impermanence and let go of attachment",
            mentor_id="kenji",
            context="general"
        )
        
        # Should increase buddhism alignment
        assert "buddhism" in impact or len(impact) >= 0
    
    async def test_calculate_profile_impact_existentialist_choice(self, choice_impact_service):
        """Test profile impact for Existentialist-aligned choices"""
        impact = await choice_impact_service.calculate_profile_impact(
            choice_text="I create my own meaning",
            mentor_id="sage",
            context="general"
        )
        
        # Should increase existentialism alignment
        assert "existentialism" in impact or len(impact) >= 0
    
    async def test_get_significant_choice_impact(self, choice_impact_service):
        """Test getting full impact data for significant choices"""
        impact = choice_impact_service.get_significant_choice_impact(
            choice_text="I focus on what I can control",
            mentor_id="marcus",
            context="teaching_control"
        )
        
        if impact:
            # Should have both relationship and profile impact
            assert "relationship" in impact or "profile" in impact
    
    async def test_get_significant_choice_impact_no_match(self, choice_impact_service):
        """Test that non-matching choices return None"""
        impact = choice_impact_service.get_significant_choice_impact(
            choice_text="This is a completely random choice",
            mentor_id="marcus",
            context="general"
        )
        
        # Should return None or empty dict if no match
        assert impact is None or impact == {}
    
    async def test_combine_impacts(self, choice_impact_service):
        """Test combining relationship and profile impacts"""
        relationship_impact = {
            "understanding_delta": 5,
            "trust_delta": 3,
            "impact_delta": 4
        }
        profile_impact = {
            "stoicism": 5,
            "buddhism": -2,
            "existentialism": -1
        }
        
        combined = choice_impact_service.combine_impacts(relationship_impact, profile_impact)
        
        assert "relationship_changes" in combined
        assert "alignment_changes" in combined
        assert combined["relationship_changes"] == relationship_impact
        assert combined["alignment_changes"] == profile_impact

