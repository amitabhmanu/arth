from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.achievement_repo import AchievementRepository
from app.database.repositories.attention_progression_repo import AttentionProgressionRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from app.database.repositories.journal_repo import JournalRepository
from app.models.achievement import Achievement
from typing import Optional, List, Dict, Any
from uuid import UUID
import json
from pathlib import Path


class AchievementService:
    def __init__(self, session: AsyncSession):
        self.achievement_repo = AchievementRepository(session)
        self.progression_repo = AttentionProgressionRepository(session)
        self.relationship_repo = RelationshipRepository(session)
        self.journal_repo = JournalRepository(session)
        self._achievement_definitions = self._load_achievement_definitions()
    
    def _load_achievement_definitions(self) -> Dict[str, Any]:
        """Load achievement definitions from JSON file"""
        current_dir = Path(__file__).parent.parent.parent
        achievements_file = current_dir / "data" / "achievements" / "achievements.json"
        
        if not achievements_file.exists():
            return {}
        
        try:
            with open(achievements_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    
    async def get_achievements(
        self,
        session_id: UUID
    ) -> List[Achievement]:
        """Get all achievements for a session"""
        return await self.achievement_repo.get_all_by_session(session_id)
    
    async def has_achievement(
        self,
        session_id: UUID,
        achievement_type: str
    ) -> bool:
        """Check if session has a specific achievement"""
        return await self.achievement_repo.has_achievement(session_id, achievement_type)
    
    async def unlock_achievement(
        self,
        session_id: UUID,
        achievement_type: str,
        metadata: Dict[str, Any] = None
    ) -> Optional[Achievement]:
        """Unlock an achievement if not already unlocked"""
        # Check if already unlocked
        if await self.has_achievement(session_id, achievement_type):
            return await self.achievement_repo.get_by_type(session_id, achievement_type)
        
        # Unlock achievement
        achievement = await self.achievement_repo.create(
            session_id=session_id,
            achievement_type=achievement_type,
            metadata=metadata or {}
        )
        
        # Update attention progression with bonus points if applicable
        await self._update_progression_for_achievement(session_id, achievement_type)
        
        return achievement
    
    async def _update_progression_for_achievement(
        self,
        session_id: UUID,
        achievement_type: str
    ):
        """Update attention progression when achievement is unlocked"""
        progression = await self.progression_repo.get_or_create(session_id)
        
        # Get achievement definition to check for bonus points
        achievement_def = self._achievement_definitions.get("achievements", {}).get(achievement_type, {})
        bonus_points = achievement_def.get("bonus_points", 0)
        
        if bonus_points > 0:
            # Add to unlocked achievements list
            unlocked = list(progression.unlocked_achievements) if progression.unlocked_achievements else []
            if achievement_type not in unlocked:
                unlocked.append(achievement_type)
            
            # Update bonus points
            new_bonus = sum(
                self._achievement_definitions.get("achievements", {}).get(ach, {}).get("bonus_points", 0)
                for ach in unlocked
            )
            
            await self.progression_repo.update(
                progression.id,
                {
                    "bonus_points": new_bonus,
                    "unlocked_achievements": unlocked
                }
            )
    
    async def check_and_unlock_achievements(
        self,
        session_id: UUID
    ) -> List[Achievement]:
        """Check for new achievements and unlock them"""
        newly_unlocked = []
        
        # Check relationship milestones
        relationships = await self.relationship_repo.get_all(session_id)
        for rel in relationships:
            level = rel.relationship_level
            if level >= 2 and not await self.has_achievement(session_id, f"relationship_level_{level}"):
                achievement = await self.unlock_achievement(
                    session_id,
                    f"relationship_level_{level}",
                    {"mentor_id": rel.mentor_id, "level": level}
                )
                if achievement:
                    newly_unlocked.append(achievement)
            
            # Check for reaching level 4 with any mentor
            if level >= 4 and not await self.has_achievement(session_id, "relationship_confidant"):
                achievement = await self.unlock_achievement(
                    session_id,
                    "relationship_confidant",
                    {"mentor_id": rel.mentor_id}
                )
                if achievement:
                    newly_unlocked.append(achievement)
        
        # Check journal milestones (if journal repo is available)
        # This would require checking journal entry count
        
        # Check exploration milestones (would require region visits)
        
        return newly_unlocked
    
    async def get_progression_bonus_points(
        self,
        session_id: UUID
    ) -> int:
        """Get total bonus points from achievements"""
        progression = await self.progression_repo.get_or_create(session_id)
        return progression.bonus_points
    
    async def get_total_attention_points(
        self,
        session_id: UUID
    ) -> int:
        """Get total attention points (base + bonus)"""
        progression = await self.progression_repo.get_or_create(session_id)
        return progression.total_points

