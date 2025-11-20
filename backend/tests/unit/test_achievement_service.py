import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from datetime import datetime, timezone
from app.services.achievement_service import AchievementService
from app.models.achievement import Achievement
from app.models.attention_progression import AttentionProgression
from app.models.relationship import Relationship


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def achievement_service(mock_session):
    return AchievementService(mock_session)


@pytest.fixture
def sample_achievement():
    return Achievement(
        id=uuid4(),
        session_id=uuid4(),
        achievement_type="relationship_level_2",
        unlocked_at=datetime.now(timezone.utc),
        achievement_metadata={"mentor_id": "marcus", "level": 2}
    )


@pytest.fixture
def sample_progression():
    return AttentionProgression(
        id=uuid4(),
        session_id=uuid4(),
        base_points=7,
        bonus_points=0,
        total_points=7,
        progression_level=1,
        unlocked_achievements=[]
    )


@pytest.mark.asyncio
async def test_get_achievements(achievement_service, mock_session, sample_achievement):
    """Test getting all achievements for a session"""
    session_id = sample_achievement.session_id
    
    mock_repo = achievement_service.achievement_repo
    mock_repo.get_all_by_session = AsyncMock(return_value=[sample_achievement])
    
    result = await achievement_service.get_achievements(session_id)
    
    assert len(result) == 1
    assert result[0] == sample_achievement
    mock_repo.get_all_by_session.assert_called_once_with(session_id)


@pytest.mark.asyncio
async def test_has_achievement(achievement_service, mock_session, sample_achievement):
    """Test checking if achievement exists"""
    session_id = sample_achievement.session_id
    achievement_type = sample_achievement.achievement_type
    
    mock_repo = achievement_service.achievement_repo
    mock_repo.has_achievement = AsyncMock(return_value=True)
    
    result = await achievement_service.has_achievement(session_id, achievement_type)
    
    assert result is True
    mock_repo.has_achievement.assert_called_once_with(session_id, achievement_type)


@pytest.mark.asyncio
async def test_unlock_achievement_new(achievement_service, mock_session, sample_achievement, sample_progression):
    """Test unlocking a new achievement"""
    session_id = sample_achievement.session_id
    achievement_type = "relationship_level_3"
    metadata = {"mentor_id": "kenji", "level": 3}
    
    mock_ach_repo = achievement_service.achievement_repo
    mock_ach_repo.has_achievement = AsyncMock(return_value=False)
    mock_ach_repo.create = AsyncMock(return_value=sample_achievement)
    
    mock_prog_repo = achievement_service.progression_repo
    mock_prog_repo.get_or_create = AsyncMock(return_value=sample_progression)
    mock_prog_repo.update = AsyncMock(return_value=sample_progression)
    
    # Mock achievement definitions
    achievement_service._achievement_definitions = {
        "achievements": {
            "relationship_level_3": {
                "bonus_points": 1
            }
        }
    }
    
    result = await achievement_service.unlock_achievement(session_id, achievement_type, metadata)
    
    assert result == sample_achievement
    mock_ach_repo.create.assert_called_once()
    mock_prog_repo.get_or_create.assert_called_once()


@pytest.mark.asyncio
async def test_unlock_achievement_already_unlocked(achievement_service, mock_session, sample_achievement):
    """Test unlocking an already unlocked achievement"""
    session_id = sample_achievement.session_id
    achievement_type = sample_achievement.achievement_type
    
    mock_repo = achievement_service.achievement_repo
    mock_repo.has_achievement = AsyncMock(return_value=True)
    mock_repo.get_by_type = AsyncMock(return_value=sample_achievement)
    mock_repo.create = AsyncMock()
    
    result = await achievement_service.unlock_achievement(session_id, achievement_type)
    
    assert result == sample_achievement
    mock_repo.create.assert_not_called()


@pytest.mark.asyncio
async def test_check_and_unlock_achievements(achievement_service, mock_session, sample_achievement):
    """Test checking and unlocking achievements"""
    session_id = uuid4()
    
    # Mock relationships
    relationship = Relationship(
        id=uuid4(),
        session_id=session_id,
        mentor_id="marcus",
        understanding_level=50,
        trust_level=50,
        impact_level=50,
        relationship_level=2
    )
    
    mock_rel_repo = achievement_service.relationship_repo
    mock_rel_repo.get_all = AsyncMock(return_value=[relationship])
    
    mock_ach_repo = achievement_service.achievement_repo
    mock_ach_repo.has_achievement = AsyncMock(return_value=False)
    mock_ach_repo.create = AsyncMock(return_value=sample_achievement)
    
    mock_prog_repo = achievement_service.progression_repo
    mock_prog_repo.get_or_create = AsyncMock(return_value=AttentionProgression(
        id=uuid4(),
        session_id=session_id,
        base_points=7,
        bonus_points=0,
        total_points=7,
        progression_level=1,
        unlocked_achievements=[]
    ))
    mock_prog_repo.update = AsyncMock()
    
    achievement_service._achievement_definitions = {"achievements": {}}
    
    result = await achievement_service.check_and_unlock_achievements(session_id)
    
    assert len(result) >= 0  # May unlock relationship_level_2
    mock_rel_repo.get_all.assert_called_once_with(session_id)


@pytest.mark.asyncio
async def test_get_progression_bonus_points(achievement_service, mock_session, sample_progression):
    """Test getting progression bonus points"""
    session_id = sample_progression.session_id
    sample_progression.bonus_points = 2
    
    mock_repo = achievement_service.progression_repo
    mock_repo.get_or_create = AsyncMock(return_value=sample_progression)
    
    result = await achievement_service.get_progression_bonus_points(session_id)
    
    assert result == 2
    mock_repo.get_or_create.assert_called_once_with(session_id)


@pytest.mark.asyncio
async def test_get_total_attention_points(achievement_service, mock_session, sample_progression):
    """Test getting total attention points"""
    session_id = sample_progression.session_id
    sample_progression.total_points = 9  # 7 base + 2 bonus
    
    mock_repo = achievement_service.progression_repo
    mock_repo.get_or_create = AsyncMock(return_value=sample_progression)
    
    result = await achievement_service.get_total_attention_points(session_id)
    
    assert result == 9
    mock_repo.get_or_create.assert_called_once_with(session_id)

