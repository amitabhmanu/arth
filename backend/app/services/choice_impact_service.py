import json
from pathlib import Path
from typing import Dict, Optional
from app.services.relationship_service import RelationshipService
from app.services.profile_service import ProfileService
from uuid import UUID


class ChoiceImpactService:
    """Service to calculate and combine choice impacts on relationships and profiles"""
    
    def __init__(
        self,
        relationship_service: RelationshipService,
        profile_service: ProfileService
    ):
        self.relationship_service = relationship_service
        self.profile_service = profile_service
        
        # Load significant choices
        choices_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "significant_choices.json"
        try:
            with open(choices_file, 'r', encoding='utf-8') as f:
                self.significant_choices = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.significant_choices = {}
    
    async def calculate_relationship_impact(
        self,
        choice_text: str,
        mentor_id: str,
        relationship_level: int,
        context: str = ""
    ) -> Dict[str, int]:
        """Calculate relationship impact deltas based on choice text and current relationship level"""
        # First, check if this matches a significant choice
        significant_impact = self._check_significant_choice(choice_text, mentor_id, context)
        if significant_impact:
            return significant_impact.get("relationship", {})
        
        # Fall back to default calculation
        return self._calculate_default_impact(choice_text, mentor_id, relationship_level)
    
    def _check_significant_choice(
        self,
        choice_text: str,
        mentor_id: str,
        context: str = ""
    ) -> Optional[Dict]:
        """Check if choice matches a significant choice definition"""
        mentor_choices = self.significant_choices.get(mentor_id, {}).get("choices", [])
        choice_lower = choice_text.lower()
        
        for choice_def in mentor_choices:
            # Check context match if specified
            choice_context = choice_def.get("context", "")
            if choice_context and context and choice_context not in context:
                continue
            
            # Check keyword match
            keywords = choice_def.get("choice_text_keywords", [])
            if any(keyword in choice_lower for keyword in keywords):
                return choice_def.get("impact", {})
        
        return None
    
    def _calculate_default_impact(
        self,
        choice_text: str,
        mentor_id: str,
        relationship_level: int
    ) -> Dict[str, int]:
        """Calculate default relationship impact (fallback)"""
        # Base deltas - can be adjusted based on choice content
        # Higher relationship levels may have different impact rates
        base_understanding = 3
        base_trust = 2
        base_impact = 4
        
        # Adjust based on relationship level
        # Level 1-2: Standard impact
        # Level 3-4: Slightly reduced impact (harder to improve)
        if relationship_level >= 3:
            base_understanding = 2
            base_trust = 1
            base_impact = 3
        
        # Check for alignment keywords that might increase impact
        choice_lower = choice_text.lower()
        
        # Stoic alignment
        if any(word in choice_lower for word in ["control", "virtue", "accept", "fate"]):
            if mentor_id == "marcus":
                base_understanding += 2
                base_trust += 1
                base_impact += 2
        
        # Buddhist alignment
        elif any(word in choice_lower for word in ["impermanence", "attachment", "mindfulness", "emptiness"]):
            if mentor_id == "kenji":
                base_understanding += 2
                base_trust += 1
                base_impact += 2
        
        # Existentialist alignment
        elif any(word in choice_lower for word in ["meaning", "create", "freedom", "authentic"]):
            if mentor_id == "sage":
                base_understanding += 2
                base_trust += 1
                base_impact += 2
        
        return {
            "understanding_delta": base_understanding,
            "trust_delta": base_trust,
            "impact_delta": base_impact
        }
    
    def get_significant_choice_impact(
        self,
        choice_text: str,
        mentor_id: str,
        context: str = ""
    ) -> Optional[Dict]:
        """Get full impact data (relationship + profile) for significant choices"""
        return self._check_significant_choice(choice_text, mentor_id, context)
    
    async def calculate_profile_impact(
        self,
        choice_text: str,
        mentor_id: str,
        context: str = ""
    ) -> Dict[str, int]:
        """Calculate profile alignment impact"""
        # First check for significant choice
        significant_impact = self._check_significant_choice(choice_text, mentor_id, context)
        if significant_impact:
            profile_impact = significant_impact.get("profile", {})
            if profile_impact:
                return profile_impact
        
        # Fall back to default calculation
        tradition = self._get_tradition_for_mentor(mentor_id)
        alignment_deltas = {}
        
        choice_lower = choice_text.lower()
        
        if tradition == "stoicism":
            if any(word in choice_lower for word in ["control", "virtue", "accept", "fate"]):
                alignment_deltas["stoicism"] = 5
                alignment_deltas["buddhism"] = -2
                alignment_deltas["existentialism"] = -1
        elif tradition == "buddhism":
            if any(word in choice_lower for word in ["impermanence", "attachment", "mindfulness", "emptiness"]):
                alignment_deltas["buddhism"] = 5
                alignment_deltas["stoicism"] = -2
                alignment_deltas["existentialism"] = -1
        elif tradition == "existentialism":
            if any(word in choice_lower for word in ["meaning", "create", "freedom", "authentic"]):
                alignment_deltas["existentialism"] = 5
                alignment_deltas["stoicism"] = -1
                alignment_deltas["buddhism"] = -1
        
        return alignment_deltas
    
    def combine_impacts(
        self,
        relationship_impact: Dict[str, int],
        profile_impact: Dict[str, int]
    ) -> Dict:
        """Combine relationship and profile impacts into a single result"""
        return {
            "relationship_changes": relationship_impact,
            "alignment_changes": profile_impact
        }
    
    def _get_tradition_for_mentor(self, mentor_id: str) -> str:
        """Map mentor ID to philosophical tradition"""
        mapping = {
            "marcus": "stoicism",
            "kenji": "buddhism",
            "sage": "existentialism",
            "lin": "confucianism"
        }
        return mapping.get(mentor_id, "unknown")

