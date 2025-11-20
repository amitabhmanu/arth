from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.session_repo import SessionRepository
from uuid import UUID
from datetime import datetime


class LensService:
    """Service to manage philosophical lens switching"""
    
    AVAILABLE_LENSES = [
        "stoicism",
        "buddhism",
        "existentialism",
        "confucianism",
        "taoism",
        "virtue_ethics",
        "ubuntu",
        "neutral"  # Default, no filter
    ]
    
    LENS_DESCRIPTIONS = {
        "stoicism": {
            "name": "Stoic Lens",
            "description": "View through the lens of control, virtue, and acceptance",
            "focus": ["control", "virtue", "acceptance", "reason"],
            "color": "#4A90A4"
        },
        "buddhism": {
            "name": "Buddhist Lens",
            "description": "View through the lens of impermanence, attachment, and emptiness",
            "focus": ["impermanence", "attachment", "emptiness", "mindfulness"],
            "color": "#7FB3C3"
        },
        "existentialism": {
            "name": "Existentialist Lens",
            "description": "View through the lens of freedom, responsibility, and meaning creation",
            "focus": ["freedom", "responsibility", "meaning", "authenticity"],
            "color": "#B8D4E3"
        },
        "confucianism": {
            "name": "Confucian Lens",
            "description": "View through the lens of duty, harmony, and proper relationships",
            "focus": ["duty", "harmony", "relationships", "propriety"],
            "color": "#8B7355"
        },
        "taoism": {
            "name": "Taoist Lens",
            "description": "View through the lens of natural flow, wu wei, and balance",
            "focus": ["flow", "wu_wei", "balance", "simplicity"],
            "color": "#5A7C4E"
        },
        "virtue_ethics": {
            "name": "Virtue Ethics Lens",
            "description": "View through the lens of character, flourishing, and practical wisdom",
            "focus": ["character", "flourishing", "wisdom", "practice"],
            "color": "#D4A574"
        },
        "ubuntu": {
            "name": "Ubuntu Lens",
            "description": "View through the lens of interconnectedness, community, and shared humanity",
            "focus": ["interconnectedness", "community", "shared_humanity", "harmony"],
            "color": "#E8C19A"
        },
        "neutral": {
            "name": "Neutral Lens",
            "description": "View without philosophical filtering",
            "focus": [],
            "color": "#CCCCCC"
        }
    }
    
    def __init__(self, session_repo: SessionRepository):
        self.session_repo = session_repo
    
    async def get_active_lens(self, session_id: UUID) -> str:
        """Get the currently active lens for a session"""
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            return "neutral"
        
        game_state = session.game_state or {}
        lens_state = game_state.get("lens", {})
        active_lens = lens_state.get("active_lens", "neutral")
        
        # Validate lens
        if active_lens not in self.AVAILABLE_LENSES:
            return "neutral"
        
        return active_lens
    
    async def set_active_lens(
        self,
        session_id: UUID,
        lens: str
    ) -> Dict[str, Any]:
        """Set the active philosophical lens"""
        if lens not in self.AVAILABLE_LENSES:
            raise ValueError(f"Invalid lens. Must be one of: {self.AVAILABLE_LENSES}")
        
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError("Session not found")
        
        game_state = session.game_state or {}
        if "lens" not in game_state:
            game_state["lens"] = {}
        
        previous_lens = game_state["lens"].get("active_lens", "neutral")
        game_state["lens"]["active_lens"] = lens
        game_state["lens"]["previous_lens"] = previous_lens
        game_state["lens"]["switched_at"] = datetime.utcnow().isoformat()
        
        # Track lens history
        if "lens_history" not in game_state["lens"]:
            game_state["lens"]["lens_history"] = []
        
        game_state["lens"]["lens_history"].append({
            "lens": lens,
            "switched_at": datetime.utcnow().isoformat(),
            "from_lens": previous_lens
        })
        
        await self.session_repo.update(session_id, {"game_state": game_state})
        
        return {
            "active_lens": lens,
            "lens_info": self.LENS_DESCRIPTIONS.get(lens, {}),
            "switched_at": game_state["lens"]["switched_at"]
        }
    
    async def get_lens_info(self, lens: Optional[str] = None) -> Dict[str, Any]:
        """Get information about a specific lens or all lenses"""
        if lens:
            if lens not in self.AVAILABLE_LENSES:
                raise ValueError(f"Invalid lens: {lens}")
            return {
                "lens": lens,
                **self.LENS_DESCRIPTIONS.get(lens, {})
            }
        else:
            return {
                "available_lenses": [
                    {
                        "lens": l,
                        **self.LENS_DESCRIPTIONS.get(l, {})
                    }
                    for l in self.AVAILABLE_LENSES
                ]
            }
    
    def apply_lens_to_dialogue_options(
        self,
        options: List[Dict[str, Any]],
        active_lens: str
    ) -> List[Dict[str, Any]]:
        """Apply lens filtering to dialogue options"""
        if active_lens == "neutral":
            return options
        
        lens_info = self.LENS_DESCRIPTIONS.get(active_lens, {})
        focus_areas = lens_info.get("focus", [])
        
        # Enhance options with lens perspective
        enhanced_options = []
        for option in options:
            enhanced_option = dict(option)
            # Add lens-specific description if available
            if "lens_descriptions" not in enhanced_option:
                enhanced_option["lens_descriptions"] = {}
            enhanced_option["lens_descriptions"][active_lens] = self._generate_lens_description(
                option.get("text", ""),
                active_lens,
                focus_areas
            )
            enhanced_options.append(enhanced_option)
        
        return enhanced_options
    
    def apply_lens_to_consequence(
        self,
        consequence: Dict[str, Any],
        active_lens: str
    ) -> Dict[str, Any]:
        """Apply lens interpretation to a consequence"""
        if active_lens == "neutral":
            return consequence
        
        lens_info = self.LENS_DESCRIPTIONS.get(active_lens, {})
        focus_areas = lens_info.get("focus", [])
        
        # Add lens interpretation
        enhanced_consequence = dict(consequence)
        if "lens_interpretations" not in enhanced_consequence:
            enhanced_consequence["lens_interpretations"] = {}
        
        enhanced_consequence["lens_interpretations"][active_lens] = self._interpret_through_lens(
            consequence,
            active_lens,
            focus_areas
        )
        
        return enhanced_consequence
    
    def _generate_lens_description(
        self,
        option_text: str,
        lens: str,
        focus_areas: List[str]
    ) -> str:
        """Generate a lens-specific description for an option"""
        # Simple mapping - could be enhanced with LLM
        lens_perspectives = {
            "stoicism": "Consider what you can control in this choice.",
            "buddhism": "Notice any attachment in this choice.",
            "existentialism": "What meaning does this choice create?",
            "confucianism": "How does this choice affect your duties?",
            "taoism": "Does this choice flow naturally?",
            "virtue_ethics": "What does this choice reveal about your character?",
            "ubuntu": "How does this choice affect the community?"
        }
        return lens_perspectives.get(lens, "")
    
    def _interpret_through_lens(
        self,
        consequence: Dict[str, Any],
        lens: str,
        focus_areas: List[str]
    ) -> str:
        """Interpret a consequence through a specific lens"""
        # Simple interpretation - could be enhanced with LLM
        lens_interpretations = {
            "stoicism": "This consequence is outside your control. Focus on your response.",
            "buddhism": "This consequence, like all things, is impermanent.",
            "existentialism": "You are responsible for how you respond to this consequence.",
            "confucianism": "This consequence affects your relationships and duties.",
            "taoism": "This consequence is part of the natural flow.",
            "virtue_ethics": "This consequence reflects your character development.",
            "ubuntu": "This consequence affects not just you, but the community."
        }
        return lens_interpretations.get(lens, "")

