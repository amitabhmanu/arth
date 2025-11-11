import json
import random
from pathlib import Path
from typing import Optional, Dict, List


class NarrativeContentService:
    """Service to load and manage narrative content (introductions, progression moments, cross-mentor references)"""
    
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

