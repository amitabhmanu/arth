import json
import random
from pathlib import Path
from typing import Optional, Dict, List


class NarrativeContentService:
    """Service to load and manage narrative content (introductions, progression moments, cross-mentor references, Act I narrative)"""
    
    def __init__(self):
        data_dir = Path(__file__).parent.parent.parent / "data" / "narrative"
        
        # Load introductions
        intro_file = data_dir / "introductions.json"
        try:
            with open(intro_file, 'r', encoding='utf-8') as f:
                self.introductions = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.introductions = {}
        
        # Load progression moments
        progression_file = data_dir / "progression_moments.json"
        try:
            with open(progression_file, 'r', encoding='utf-8') as f:
                self.progression_moments = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.progression_moments = {}
        
        # Load cross-mentor references
        references_file = data_dir / "cross_mentor_references.json"
        try:
            with open(references_file, 'r', encoding='utf-8') as f:
                self.cross_mentor_references = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.cross_mentor_references = {}
        
        # Load Act I content
        act1_dir = data_dir / "act1"
        try:
            # Disruption triggers
            disruption_file = act1_dir / "disruption_triggers.json"
            with open(disruption_file, 'r', encoding='utf-8') as f:
                disruption_data = json.load(f)
                self.disruption_triggers = disruption_data.get("triggers", [])
                self.default_trigger = disruption_data.get("default_trigger", "loss_of_meaning")
        except (FileNotFoundError, json.JSONDecodeError):
            self.disruption_triggers = []
            self.default_trigger = "loss_of_meaning"
        
        try:
            # First encounter
            first_encounter_file = act1_dir / "first_encounter.json"
            with open(first_encounter_file, 'r', encoding='utf-8') as f:
                first_encounter_data = json.load(f)
                self.first_encounters = first_encounter_data.get("encounters", {})
        except (FileNotFoundError, json.JSONDecodeError):
            self.first_encounters = {}
        
        try:
            # Journey choice
            journey_choice_file = act1_dir / "journey_choice.json"
            with open(journey_choice_file, 'r', encoding='utf-8') as f:
                self.journey_choice = json.load(f).get("choice_moment", {})
        except (FileNotFoundError, json.JSONDecodeError):
            self.journey_choice = {}
        
        try:
            # Act I transition
            transition_file = act1_dir / "act1_transition.json"
            with open(transition_file, 'r', encoding='utf-8') as f:
                self.act1_transition = json.load(f).get("transition", {})
        except (FileNotFoundError, json.JSONDecodeError):
            self.act1_transition = {}
    
    def get_introduction(
        self,
        mentor_id: str
    ) -> Optional[Dict]:
        """Get introduction data for a mentor's first meeting"""
        return self.introductions.get(mentor_id, {}).get("first_meeting")
    
    def get_progression_moment(
        self,
        mentor_id: str,
        from_level: int,
        to_level: int
    ) -> Optional[Dict]:
        """Get progression moment data for a level transition"""
        level_key = f"level_{from_level}_to_{to_level}"
        return self.progression_moments.get(level_key, {}).get(mentor_id)
    
    def get_cross_mentor_reference(
        self,
        current_mentor_id: str,
        other_mentor_id: str,
        relationship_level: int
    ) -> Optional[str]:
        """Get a cross-mentor reference template"""
        ref_key = f"{current_mentor_id}_about_{other_mentor_id}"
        ref_data = self.cross_mentor_references.get(ref_key)
        
        if not ref_data:
            return None
        
        required_level = ref_data.get("relationship_level_required", 3)
        if relationship_level < required_level:
            return None
        
        templates = ref_data.get("templates", [])
        if templates:
            return random.choice(templates)
        
        return None
    
    def get_cross_mentor_context(
        self,
        current_mentor_id: str,
        other_mentors: List[Dict],
        min_level: int = 3
    ) -> Dict[str, str]:
        """Build cross-mentor context dictionary with references"""
        context = {}
        
        for other_mentor in other_mentors:
            other_mentor_id = other_mentor.get("mentor_id")
            other_level = other_mentor.get("relationship_level", 0)
            
            if other_level >= min_level:
                reference = self.get_cross_mentor_reference(
                    current_mentor_id,
                    other_mentor_id,
                    other_level
                )
                if reference:
                    context[other_mentor_id] = reference
        
        return context
    
    def get_disruption_trigger(self, trigger_id: Optional[str] = None) -> Optional[Dict]:
        """Get a disruption trigger by ID, or return default"""
        if trigger_id:
            for trigger in self.disruption_triggers:
                if trigger.get("id") == trigger_id:
                    return trigger
        # Return default trigger
        for trigger in self.disruption_triggers:
            if trigger.get("id") == self.default_trigger:
                return trigger
        return self.disruption_triggers[0] if self.disruption_triggers else None
    
    def get_all_disruption_triggers(self) -> List[Dict]:
        """Get all available disruption triggers"""
        return self.disruption_triggers
    
    def get_first_encounter(self, mentor_id: str) -> Optional[Dict]:
        """Get first encounter data for a mentor"""
        return self.first_encounters.get(mentor_id)
    
    def get_journey_choice_data(self) -> Optional[Dict]:
        """Get the journey choice moment data"""
        return self.journey_choice
    
    def get_act1_transition_data(self) -> Optional[Dict]:
        """Get Act I to Act II transition data"""
        return self.act1_transition
    
    def check_act1_completion_requirements(
        self,
        game_state: Dict,
        relationships: List[Dict],
        dialogue_count: int
    ) -> Dict[str, bool]:
        """Check if Act I completion requirements are met"""
        if not self.act1_transition:
            return {"met": False, "requirements": {}}
        
        requirements = self.act1_transition.get("completion_requirements", {})
        checks = {
            "min_mentors_met": len([r for r in relationships if r.get("relationship_level", 0) >= 1]) >= requirements.get("min_mentors_met", 3),
            "min_relationship_level": any(r.get("relationship_level", 0) >= requirements.get("min_relationship_level", 2) for r in relationships),
            "min_dialogue_exchanges": dialogue_count >= requirements.get("min_dialogue_exchanges", 15),
            "journey_choice_completed": game_state.get("act1", {}).get("journey_begun", False),
            "first_synthesis_crisis_resolved": game_state.get("synthesis", {}).get("first_crisis_resolved", False)
        }
        
        all_met = all(checks.values())
        return {
            "met": all_met,
            "requirements": checks,
            "requirements_data": requirements
        }

