import pytest
import pytest_asyncio
from uuid import UUID, uuid4
from datetime import datetime
from app.services.relationship_service import RelationshipService
from app.models.relationship import Relationship


@pytest.mark.asyncio
class TestRelationshipService:
    """Test suite for RelationshipService"""
    
    @pytest_asyncio.fixture
    async def relationship_service(self, db_session):
        """Create RelationshipService instance"""
        return RelationshipService(db_session)
    
    @pytest.fixture
    def mock_session_id(self):
        """Generate a test session ID"""
        return uuid4()
    
    @pytest.fixture
    def mock_mentor_id(self):
        """Test mentor ID"""
        return "marcus"
    
    async def test_get_relationship_not_found(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test getting a relationship that doesn't exist"""
        relationship = await relationship_service.get_relationship(mock_session_id, mock_mentor_id)
        assert relationship is None
    
    async def test_get_relationship_exists(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test getting an existing relationship"""
        # Create a relationship first
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=8,
            impact_delta=12,
            trigger="test"
        )
        
        # Get it
        relationship = await relationship_service.get_relationship(mock_session_id, mock_mentor_id)
        assert relationship is not None
        assert relationship.mentor_id == mock_mentor_id
        assert relationship.understanding_level == 10
        assert relationship.trust_level == 8
        assert relationship.impact_level == 12
    
    async def test_get_all_relationships_empty(self, relationship_service, mock_session_id):
        """Test getting all relationships when none exist"""
        relationships = await relationship_service.get_all_relationships(mock_session_id)
        assert relationships == []
    
    async def test_get_all_relationships_multiple(self, relationship_service, mock_session_id):
        """Test getting all relationships for a session"""
        # Create relationships with multiple mentors
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id="marcus",
            understanding_delta=10,
            trust_delta=8,
            impact_delta=12,
            trigger="test"
        )
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id="kenji",
            understanding_delta=15,
            trust_delta=10,
            impact_delta=14,
            trigger="test"
        )
        
        relationships = await relationship_service.get_all_relationships(mock_session_id)
        assert len(relationships) == 2
        mentor_ids = {r.mentor_id for r in relationships}
        assert "marcus" in mentor_ids
        assert "kenji" in mentor_ids
    
    async def test_update_relationship_creates_new(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that update_relationship creates a new relationship if none exists"""
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=5,
            trust_delta=3,
            impact_delta=4,
            trigger="first_meeting"
        )
        
        assert relationship is not None
        assert relationship.mentor_id == mock_mentor_id
        assert relationship.understanding_level == 5
        assert relationship.trust_level == 3
        assert relationship.impact_level == 4
        assert relationship.relationship_level == 1  # Initial level
        assert len(relationship.progression_history) == 1  # Initial entry
    
    async def test_update_relationship_increases_values(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that update_relationship increases existing values"""
        # Create initial relationship
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=8,
            impact_delta=12,
            trigger="initial"
        )
        
        # Update with deltas
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=5,
            trust_delta=3,
            impact_delta=4,
            trigger="dialogue"
        )
        
        assert relationship.understanding_level == 15
        assert relationship.trust_level == 11
        assert relationship.impact_level == 16
    
    async def test_update_relationship_clamps_to_100(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that values are clamped to maximum of 100"""
        # Set initial values to 95 (using multiple updates since deltas are limited to 50)
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="initial"
        )
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=45,
            trust_delta=45,
            impact_delta=45,
            trigger="dialogue"
        )
        
        # Try to add 10 more (should clamp to 100)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger="dialogue"
        )
        
        assert relationship.understanding_level == 100
        assert relationship.trust_level == 100
        assert relationship.impact_level == 100
    
    async def test_update_relationship_clamps_to_0(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that values are clamped to minimum of 0"""
        # Set initial values to 10
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger="initial"
        )
        
        # Try to subtract 20 (should clamp to 0)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=-20,
            trust_delta=-20,
            impact_delta=-20,
            trigger="dialogue"
        )
        
        assert relationship.understanding_level == 0
        assert relationship.trust_level == 0
        assert relationship.impact_level == 0
    
    async def test_calculate_level_1(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level calculation for Level 1 (avg < 26)"""
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=20,
            trust_delta=20,
            impact_delta=20,
            trigger="test"
        )
        
        assert relationship.relationship_level == 1
    
    async def test_calculate_level_2(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level calculation for Level 2 (avg 26-50)"""
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=30,
            trust_delta=30,
            impact_delta=30,
            trigger="test"
        )
        
        assert relationship.relationship_level == 2
    
    async def test_calculate_level_3(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level calculation for Level 3 (avg 51-75)"""
        # Build up to level 3 using multiple updates (deltas limited to 50)
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="initial"
        )
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger="test"
        )
        
        assert relationship.relationship_level == 3
    
    async def test_calculate_level_4(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level calculation for Level 4 (avg >= 76)"""
        # Build up to level 4 using multiple updates
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="initial"
        )
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=30,
            trust_delta=30,
            impact_delta=30,
            trigger="test"
        )
        
        assert relationship.relationship_level == 4
    
    async def test_calculate_level_boundary_26(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level at boundary 26 (should be Level 2)"""
        # Average of 25.9 should be Level 1
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=25,
            trust_delta=25,
            impact_delta=27,
            trigger="test"
        )
        # Average = (25+25+27)/3 = 25.67 -> Level 1
        assert relationship.relationship_level == 1
        
        # Average of 26 should be Level 2
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=0,
            trust_delta=0,
            impact_delta=1,  # Now 26, 26, 28 -> avg 26.67 -> Level 2
            trigger="test"
        )
        assert relationship.relationship_level == 2
    
    async def test_calculate_level_boundary_51(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level at boundary 51 (should be Level 3)"""
        # Build to level 2 first
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="initial"
        )
        # Average = 50 -> Level 2
        relationship = await relationship_service.get_relationship(mock_session_id, mock_mentor_id)
        assert relationship.relationship_level == 2
        
        # Average of 51 should be Level 3
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=1,
            trust_delta=1,
            impact_delta=1,  # Now 51, 51, 51 -> avg 51 -> Level 3
            trigger="test"
        )
        assert relationship.relationship_level == 3
    
    async def test_calculate_level_boundary_76(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test relationship level at boundary 76 (should be Level 4)"""
        # Build to level 3 first
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="initial"
        )
        await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=25,
            trust_delta=25,
            impact_delta=25,
            trigger="dialogue"
        )
        # Average = 75 -> Level 3
        relationship = await relationship_service.get_relationship(mock_session_id, mock_mentor_id)
        assert relationship.relationship_level == 3
        
        # Average of 76 should be Level 4
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=1,
            trust_delta=1,
            impact_delta=1,  # Now 76, 76, 76 -> avg 76 -> Level 4
            trigger="test"
        )
        assert relationship.relationship_level == 4
    
    async def test_progression_history_on_level_change(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that progression history is updated when level changes"""
        # Start at level 1 (average 20)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=20,
            trust_delta=20,
            impact_delta=20,
            trigger="initial"
        )
        assert len(relationship.progression_history) == 1  # Initial entry
        assert relationship.progression_history[0]["level"] == 1
        
        # Progress to level 2 (average 30, which is >= 26)
        # Need to add enough to cross the threshold (26)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger="dialogue"
        )
        # Check if level actually changed (average should be 30, which is level 2)
        assert relationship.relationship_level == 2, f"Expected level 2, got {relationship.relationship_level} (avg: {(relationship.understanding_level + relationship.trust_level + relationship.impact_level) / 3})"
        # Refresh relationship to get updated progression history
        relationship = await relationship_service.get_relationship(mock_session_id, mock_mentor_id)
        # Progression history should have 2 entries if level changed
        if relationship.relationship_level == 2:
            assert len(relationship.progression_history) == 2
            assert relationship.progression_history[1]["level"] == 2
            assert relationship.progression_history[1]["trigger"] == "dialogue"
            assert "timestamp" in relationship.progression_history[1]
        
        # Progress to level 3 (average 51, which is >= 51)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=21,
            trust_delta=21,
            impact_delta=21,
            trigger="questline"
        )
        assert len(relationship.progression_history) == 3
        assert relationship.progression_history[2]["level"] == 3
    
    async def test_progression_history_no_change_when_level_same(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that progression history is NOT updated when level doesn't change"""
        # Start at level 1
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=20,
            trust_delta=20,
            impact_delta=20,
            trigger="initial"
        )
        initial_history_length = len(relationship.progression_history)
        
        # Update but stay at level 1
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=2,
            trust_delta=2,
            impact_delta=2,
            trigger="dialogue"
        )
        
        # History should not have increased
        assert len(relationship.progression_history) == initial_history_length
    
    async def test_update_relationship_validates_delta_ranges(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that update_relationship validates delta ranges (-50 to +50)"""
        # Test understanding_delta out of range
        with pytest.raises(ValueError, match="understanding_delta must be between"):
            await relationship_service.update_relationship(
                session_id=mock_session_id,
                mentor_id=mock_mentor_id,
                understanding_delta=51,
                trust_delta=0,
                impact_delta=0,
                trigger="test"
            )
        
        with pytest.raises(ValueError, match="understanding_delta must be between"):
            await relationship_service.update_relationship(
                session_id=mock_session_id,
                mentor_id=mock_mentor_id,
                understanding_delta=-51,
                trust_delta=0,
                impact_delta=0,
                trigger="test"
            )
        
        # Test trust_delta out of range
        with pytest.raises(ValueError, match="trust_delta must be between"):
            await relationship_service.update_relationship(
                session_id=mock_session_id,
                mentor_id=mock_mentor_id,
                understanding_delta=0,
                trust_delta=51,
                impact_delta=0,
                trigger="test"
            )
        
        # Test impact_delta out of range
        with pytest.raises(ValueError, match="impact_delta must be between"):
            await relationship_service.update_relationship(
                session_id=mock_session_id,
                mentor_id=mock_mentor_id,
                understanding_delta=0,
                trust_delta=0,
                impact_delta=51,
                trigger="test"
            )
    
    async def test_update_relationship_allows_boundary_values(self, relationship_service, mock_session_id, mock_mentor_id):
        """Test that boundary values (-50 and +50) are allowed"""
        # Test +50 (should work)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=50,
            trust_delta=50,
            impact_delta=50,
            trigger="test"
        )
        assert relationship.understanding_level == 50
        assert relationship.trust_level == 50
        assert relationship.impact_level == 50
        
        # Test -50 (should work)
        relationship = await relationship_service.update_relationship(
            session_id=mock_session_id,
            mentor_id=mock_mentor_id,
            understanding_delta=-50,
            trust_delta=-50,
            impact_delta=-50,
            trigger="test"
        )
        assert relationship.understanding_level == 0  # Clamped
        assert relationship.trust_level == 0  # Clamped
        assert relationship.impact_level == 0  # Clamped

