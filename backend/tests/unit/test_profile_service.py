import pytest
import pytest_asyncio
from uuid import UUID, uuid4
from app.services.profile_service import ProfileService
from app.models.profile import PhilosophicalProfile


@pytest.mark.asyncio
class TestProfileService:
    """Test suite for ProfileService"""
    
    @pytest_asyncio.fixture
    async def profile_service(self, db_session):
        """Create ProfileService instance"""
        return ProfileService(db_session)
    
    @pytest.fixture
    def mock_session_id(self):
        """Generate a test session ID"""
        return uuid4()
    
    async def test_get_profile_not_found(self, profile_service, mock_session_id):
        """Test getting a profile that doesn't exist"""
        profile = await profile_service.get_profile(mock_session_id)
        assert profile is None
    
    async def test_get_profile_exists(self, profile_service, mock_session_id):
        """Test getting an existing profile"""
        # Create a profile first
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I control my actions and responses",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        # Get it
        profile = await profile_service.get_profile(mock_session_id)
        assert profile is not None
        assert profile.session_id == mock_session_id
        assert "stoicism" in profile.alignment_scores
    
    async def test_analyze_choice_creates_profile(self, profile_service, mock_session_id):
        """Test that analyze_choice creates a profile if none exists"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I control my actions and responses",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        assert "alignment_changes" in result
        assert "stoicism" in result["alignment_changes"]
        assert result["alignment_changes"]["stoicism"] > 0
        
        # Verify profile was created
        profile = await profile_service.get_profile(mock_session_id)
        assert profile is not None
    
    async def test_analyze_choice_stoic_alignment(self, profile_service, mock_session_id):
        """Test that stoic choices increase stoicism alignment"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I focus on what I can control",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        assert result["alignment_changes"]["stoicism"] > 0
        assert result["alignment_changes"]["buddhism"] < 0
        assert result["alignment_changes"]["existentialism"] < 0
        
        profile = await profile_service.get_profile(mock_session_id)
        assert profile.alignment_scores["stoicism"] > 0
    
    async def test_analyze_choice_buddhist_alignment(self, profile_service, mock_session_id):
        """Test that buddhist choices increase buddhism alignment"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I accept impermanence and let go of attachment",
            choice_type="guided",
            context="dialogue_with_kenji",
            mentor_id="kenji"
        )
        
        assert result["alignment_changes"]["buddhism"] > 0
        assert result["alignment_changes"]["stoicism"] < 0
        assert result["alignment_changes"]["existentialism"] < 0
        
        profile = await profile_service.get_profile(mock_session_id)
        assert profile.alignment_scores["buddhism"] > 0
    
    async def test_analyze_choice_existentialist_alignment(self, profile_service, mock_session_id):
        """Test that existentialist choices increase existentialism alignment"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I create my own meaning and live authentically",
            choice_type="guided",
            context="dialogue_with_sage",
            mentor_id="sage"
        )
        
        assert result["alignment_changes"]["existentialism"] > 0
        assert result["alignment_changes"]["stoicism"] < 0
        assert result["alignment_changes"]["buddhism"] < 0
        
        profile = await profile_service.get_profile(mock_session_id)
        assert profile.alignment_scores["existentialism"] > 0
    
    async def test_analyze_choice_clamps_scores(self, profile_service, mock_session_id):
        """Test that alignment scores are clamped to 0-100"""
        # Make many stoic choices to push score high
        for _ in range(20):
            await profile_service.analyze_choice(
                session_id=mock_session_id,
                choice_text="I control my actions",
                choice_type="guided",
                context="dialogue_with_marcus",
                mentor_id="marcus"
            )
        
        profile = await profile_service.get_profile(mock_session_id)
        assert profile.alignment_scores["stoicism"] <= 100
    
    async def test_analyze_choice_detects_pattern(self, profile_service, mock_session_id):
        """Test that analyze_choice detects choice patterns"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I focus on what I can control",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        assert "pattern_detected" in result
        assert result["pattern_detected"] is not None
        
        profile = await profile_service.get_profile(mock_session_id)
        assert len(profile.choice_patterns) > 0
        assert any(p["pattern"] == result["pattern_detected"] for p in profile.choice_patterns)
    
    async def test_analyze_choice_tracks_pattern_frequency(self, profile_service, mock_session_id):
        """Test that choice patterns track frequency"""
        # Make the same choice multiple times
        for i in range(3):
            result = await profile_service.analyze_choice(
                session_id=mock_session_id,
                choice_text="I focus on what I can control",
                choice_type="guided",
                context="dialogue_with_marcus",
                mentor_id="marcus"
            )
            # Verify pattern is detected
            assert result["pattern_detected"] == "focus_on_control"
            # Refresh profile after each update to ensure we're working with latest data
            profile = await profile_service.get_profile(mock_session_id)
            if profile:
                pattern = next((p for p in profile.choice_patterns if p["pattern"] == "focus_on_control"), None)
                if pattern:
                    # Pattern frequency should increase with each call
                    assert pattern["frequency"] == i + 1
        
        # Get final profile
        profile = await profile_service.get_profile(mock_session_id)
        pattern = next((p for p in profile.choice_patterns if p["pattern"] == "focus_on_control"), None)
        assert pattern is not None
        assert pattern["frequency"] == 3  # Should be exactly 3 after 3 calls
    
    async def test_update_dominant_traditions(self, profile_service, mock_session_id):
        """Test that dominant traditions are calculated correctly"""
        # Add stoic alignment
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I control my actions",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        # Add buddhist alignment
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I accept impermanence",
            choice_type="guided",
            context="dialogue_with_kenji",
            mentor_id="kenji"
        )
        
        profile = await profile_service.get_profile(mock_session_id)
        
        # Should have dominant traditions
        assert len(profile.dominant_traditions) > 0
        assert len(profile.dominant_traditions) <= 3
        
        # Should be sorted by score (descending)
        scores = [dt["score"] for dt in profile.dominant_traditions]
        assert scores == sorted(scores, reverse=True)
    
    async def test_update_dominant_traditions_single_tradition(self, profile_service, mock_session_id):
        """Test dominant traditions with single strong alignment"""
        # Make many stoic choices
        for _ in range(5):
            await profile_service.analyze_choice(
                session_id=mock_session_id,
                choice_text="I control my actions",
                choice_type="guided",
                context="dialogue_with_marcus",
                mentor_id="marcus"
            )
        
        profile = await profile_service.get_profile(mock_session_id)
        
        # Stoicism should be dominant
        assert len(profile.dominant_traditions) >= 1
        assert profile.dominant_traditions[0]["tradition"] == "stoicism"
        assert profile.dominant_traditions[0]["score"] > 0
    
    async def test_analyze_choice_updates_existing_profile(self, profile_service, mock_session_id):
        """Test that analyze_choice updates an existing profile"""
        # Create initial profile
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I control my actions",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        initial_profile = await profile_service.get_profile(mock_session_id)
        initial_stoicism = initial_profile.alignment_scores["stoicism"]
        
        # Make another choice
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I accept what I cannot control",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        updated_profile = await profile_service.get_profile(mock_session_id)
        assert updated_profile.alignment_scores["stoicism"] > initial_stoicism
    
    async def test_analyze_choice_neutral_choice(self, profile_service, mock_session_id):
        """Test that neutral choices don't significantly change alignment"""
        result = await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I'm not sure what to think",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        
        # Alignment changes should be minimal or zero
        total_change = sum(abs(v) for v in result["alignment_changes"].values())
        assert total_change <= 2  # Very small changes for neutral choices
    
    async def test_analyze_choice_mixed_alignment(self, profile_service, mock_session_id):
        """Test that mixed choices create balanced alignment"""
        # Make choices from different traditions
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I control my actions",
            choice_type="guided",
            context="dialogue_with_marcus",
            mentor_id="marcus"
        )
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I accept impermanence",
            choice_type="guided",
            context="dialogue_with_kenji",
            mentor_id="kenji"
        )
        await profile_service.analyze_choice(
            session_id=mock_session_id,
            choice_text="I create my own meaning",
            choice_type="guided",
            context="dialogue_with_sage",
            mentor_id="sage"
        )
        
        profile = await profile_service.get_profile(mock_session_id)
        
        # Should have multiple traditions with scores
        assert profile.alignment_scores["stoicism"] > 0
        assert profile.alignment_scores["buddhism"] > 0
        assert profile.alignment_scores["existentialism"] > 0
        
        # Should have multiple dominant traditions
        assert len(profile.dominant_traditions) >= 2

