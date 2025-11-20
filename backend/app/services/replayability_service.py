from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.session_repo import SessionRepository
from app.database.repositories.achievement_repo import AchievementRepository
from app.database.repositories.memory_repo import MemoryRepository
from app.database.repositories.investigation_repo import InvestigationRepository
from app.database.repositories.attention_progression_repo import AttentionProgressionRepository
from app.models.user import User
from uuid import UUID
import logging

logger = logging.getLogger(__name__)


class ReplayabilityService:
    """Service for managing replayability features: New Game+, challenge modes, path selection"""
    
    CHALLENGE_MODES = {
        "hardcore": {
            "name": "Hardcore",
            "description": "Limited attention points, no hints, permadeath on major failures",
            "attention_points_multiplier": 0.7,
            "hints_enabled": False,
            "achievement_bonus": 1.5
        },
        "minimalist": {
            "name": "Minimalist",
            "description": "Focus on core experiences, reduced content",
            "attention_points_multiplier": 0.8,
            "content_reduction": 0.3,
            "achievement_bonus": 1.2
        },
        "explorer": {
            "name": "Explorer",
            "description": "Bonus attention points, easier discovery",
            "attention_points_multiplier": 1.3,
            "discovery_bonus": 1.5,
            "achievement_bonus": 0.9
        },
        "philosopher": {
            "name": "Philosopher",
            "description": "Deep dive into philosophical content, extended dialogues",
            "attention_points_multiplier": 1.0,
            "dialogue_depth_multiplier": 1.5,
            "achievement_bonus": 1.1
        }
    }
    
    STARTING_PATHS = {
        "rationalist": {
            "name": "Rationalist Path",
            "description": "Start with emphasis on logic and reason",
            "initial_mentor": "marcus",
            "starting_region": "mountain_monasteries",
            "philosophical_bonus": {"rationalism": 10}
        },
        "mystic": {
            "name": "Mystic Path",
            "description": "Begin with mystical and intuitive approaches",
            "initial_mentor": "kenji",
            "starting_region": "mountain_monasteries",
            "philosophical_bonus": {"mysticism": 10}
        },
        "pragmatist": {
            "name": "Pragmatist Path",
            "description": "Focus on practical application and results",
            "initial_mentor": "river",
            "starting_region": "pragmatic_workshops",
            "philosophical_bonus": {"pragmatism": 10}
        },
        "balanced": {
            "name": "Balanced Path",
            "description": "No specific emphasis, explore freely",
            "initial_mentor": None,
            "starting_region": None,
            "philosophical_bonus": {}
        }
    }
    
    def __init__(self, session: AsyncSession):
        self.session_repo = SessionRepository(session)
        self.achievement_repo = AchievementRepository(session)
        self.memory_repo = MemoryRepository(session)
        self.investigation_repo = InvestigationRepository(session)
        self.progression_repo = AttentionProgressionRepository(session)
    
    async def create_new_game_plus(
        self,
        user: User,
        source_session_id: UUID,
        session_name: Optional[str] = None,
        challenge_mode: Optional[str] = None,
        selected_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a New Game+ session with bonuses from a completed game"""
        # Get source session
        source_session = await self.session_repo.get_by_id(source_session_id)
        if not source_session:
            raise ValueError("Source session not found")
        
        if source_session.user_id != user.id:
            raise ValueError("Source session does not belong to user")
        
        # Calculate bonuses from source session
        bonuses = await self._calculate_ng_plus_bonuses(source_session_id)
        
        # Apply challenge mode modifiers if specified
        if challenge_mode and challenge_mode in self.CHALLENGE_MODES:
            mode_config = self.CHALLENGE_MODES[challenge_mode]
            bonuses["challenge_mode"] = challenge_mode
            bonuses["attention_points_bonus"] = bonuses.get("attention_points_bonus", 0) * mode_config.get("attention_points_multiplier", 1.0)
        
        # Create new session with NG+ bonuses
        game_state = {
            "currentMentor": None,
            "dialogueState": {
                "currentSequence": 0,
                "lastMentorMessage": None,
                "lastPlayerInput": None
            },
            "choices": [],
            "relationships": {},
            "philosophicalProfile": bonuses.get("philosophical_profile", {}),
            "worldState": {},
            "ng_plus": True,
            "ng_plus_bonuses": bonuses
        }
        
        # Apply starting path if selected
        if selected_path and selected_path in self.STARTING_PATHS:
            path_config = self.STARTING_PATHS[selected_path]
            game_state["currentMentor"] = path_config.get("initial_mentor")
            game_state["currentRegion"] = path_config.get("starting_region")
            if path_config.get("philosophical_bonus"):
                for key, value in path_config["philosophical_bonus"].items():
                    game_state["philosophicalProfile"][key] = game_state["philosophicalProfile"].get(key, 0) + value
        
        new_session = await self.session_repo.create(
            user_id=user.id,
            session_name=session_name or f"{source_session.session_name} +",
            game_state=game_state,
            game_mode="new_game_plus",
            challenge_mode=challenge_mode,
            source_session_id=source_session_id,
            selected_path=selected_path,
            ng_plus_bonuses=bonuses
        )
        
        return {
            "id": str(new_session.id),
            "session_name": new_session.session_name,
            "game_mode": "new_game_plus",
            "challenge_mode": challenge_mode,
            "selected_path": selected_path,
            "bonuses": bonuses,
            "source_session_id": str(source_session_id)
        }
    
    async def create_challenge_mode_session(
        self,
        user: User,
        challenge_mode: str,
        session_name: Optional[str] = None,
        selected_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new session with a challenge mode"""
        if challenge_mode not in self.CHALLENGE_MODES:
            raise ValueError(f"Invalid challenge mode: {challenge_mode}")
        
        mode_config = self.CHALLENGE_MODES[challenge_mode]
        
        # Create game state with challenge mode settings
        game_state = {
            "currentMentor": None,
            "dialogueState": {
                "currentSequence": 0,
                "lastMentorMessage": None,
                "lastPlayerInput": None
            },
            "choices": [],
            "relationships": {},
            "philosophicalProfile": {},
            "worldState": {},
            "challenge_mode": challenge_mode,
            "challenge_config": mode_config
        }
        
        # Apply starting path if selected
        if selected_path and selected_path in self.STARTING_PATHS:
            path_config = self.STARTING_PATHS[selected_path]
            game_state["currentMentor"] = path_config.get("initial_mentor")
            game_state["currentRegion"] = path_config.get("starting_region")
            if path_config.get("philosophical_bonus"):
                for key, value in path_config["philosophical_bonus"].items():
                    game_state["philosophicalProfile"][key] = game_state["philosophicalProfile"].get(key, 0) + value
        
        new_session = await self.session_repo.create(
            user_id=user.id,
            session_name=session_name or f"{mode_config['name']} Mode",
            game_state=game_state,
            game_mode="challenge",
            challenge_mode=challenge_mode,
            selected_path=selected_path
        )
        
        return {
            "id": str(new_session.id),
            "session_name": new_session.session_name,
            "game_mode": "challenge",
            "challenge_mode": challenge_mode,
            "challenge_config": mode_config,
            "selected_path": selected_path
        }
    
    async def create_path_selected_session(
        self,
        user: User,
        selected_path: str,
        session_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new session with a selected starting path"""
        if selected_path not in self.STARTING_PATHS:
            raise ValueError(f"Invalid starting path: {selected_path}")
        
        path_config = self.STARTING_PATHS[selected_path]
        
        game_state = {
            "currentMentor": path_config.get("initial_mentor"),
            "dialogueState": {
                "currentSequence": 0,
                "lastMentorMessage": None,
                "lastPlayerInput": None
            },
            "choices": [],
            "relationships": {},
            "philosophicalProfile": path_config.get("philosophical_bonus", {}),
            "worldState": {},
            "currentRegion": path_config.get("starting_region"),
            "selected_path": selected_path
        }
        
        new_session = await self.session_repo.create(
            user_id=user.id,
            session_name=session_name or f"{path_config['name']}",
            game_state=game_state,
            selected_path=selected_path
        )
        
        return {
            "id": str(new_session.id),
            "session_name": new_session.session_name,
            "selected_path": selected_path,
            "path_config": path_config
        }
    
    async def _calculate_ng_plus_bonuses(
        self,
        source_session_id: UUID
    ) -> Dict[str, Any]:
        """Calculate bonuses from a completed game session"""
        bonuses = {
            "attention_points_bonus": 0,
            "achievement_bonus": 0,
            "memory_bonus": 0,
            "investigation_bonus": 0,
            "philosophical_profile": {}
        }
        
        # Get achievements
        achievements = await self.achievement_repo.get_by_session(source_session_id)
        completed_achievements = [a for a in achievements if a.unlocked_at is not None]
        bonuses["achievement_count"] = len(completed_achievements)
        bonuses["achievement_bonus"] = min(len(completed_achievements) * 0.1, 2.0)  # Max 2x bonus
        
        # Get memories
        memories = await self.memory_repo.get_by_session(source_session_id)
        bonuses["memory_count"] = len(memories)
        bonuses["memory_bonus"] = min(len(memories) * 0.05, 1.0)  # Max 1x bonus
        
        # Get completed investigations
        investigations = await self.investigation_repo.get_investigations(source_session_id, completed=True)
        bonuses["investigation_count"] = len(investigations)
        bonuses["investigation_bonus"] = min(len(investigations) * 0.1, 1.5)  # Max 1.5x bonus
        
        # Calculate attention points bonus
        progression = await self.progression_repo.get_by_session(source_session_id)
        if progression:
            base_points = 7
            total_bonus = bonuses["achievement_bonus"] + bonuses["memory_bonus"] + bonuses["investigation_bonus"]
            bonuses["attention_points_bonus"] = int(base_points * total_bonus)
        
        # Get philosophical profile from source session (if available)
        source_session = await self.session_repo.get_by_id(source_session_id)
        if source_session and source_session.game_state:
            profile = source_session.game_state.get("philosophicalProfile", {})
            bonuses["philosophical_profile"] = profile
        
        return bonuses
    
    def get_available_challenge_modes(self) -> List[Dict[str, Any]]:
        """Get list of available challenge modes"""
        return [
            {
                "id": mode_id,
                **config
            }
            for mode_id, config in self.CHALLENGE_MODES.items()
        ]
    
    def get_available_paths(self) -> List[Dict[str, Any]]:
        """Get list of available starting paths"""
        return [
            {
                "id": path_id,
                **config
            }
            for path_id, config in self.STARTING_PATHS.items()
        ]

