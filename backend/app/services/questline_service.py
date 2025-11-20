import json
from pathlib import Path
from typing import Optional, Dict, List


class QuestlineService:
    """Service to manage questlines and narrative beats"""
    
    def __init__(self):
        questline_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "questlines.json"
        try:
            with open(questline_file, 'r', encoding='utf-8') as f:
                self.questlines = json.load(f)
        except FileNotFoundError:
            self.questlines = {}
        except json.JSONDecodeError:
            self.questlines = {}
        
        # Load regional questlines
        regional_questline_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "act2" / "regional_questlines.json"
        try:
            with open(regional_questline_file, 'r', encoding='utf-8') as f:
                self.regional_questlines = json.load(f)
        except FileNotFoundError:
            self.regional_questlines = {}
        except json.JSONDecodeError:
            self.regional_questlines = {}
        
        # Load multi-mentor questlines
        multi_mentor_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "multi_mentor_questlines.json"
        try:
            with open(multi_mentor_file, 'r', encoding='utf-8') as f:
                self.multi_mentor_questlines = json.load(f)
        except FileNotFoundError:
            self.multi_mentor_questlines = {}
        except json.JSONDecodeError:
            self.multi_mentor_questlines = {}
    
    def get_available_questlines(
        self,
        mentor_id: str,
        relationship_level: int
    ) -> List[Dict]:
        """Get questlines available for a mentor at current relationship level"""
        mentor_questlines = self.questlines.get(mentor_id, {})
        available = []
        
        for questline_id, questline in mentor_questlines.items():
            required_level = questline.get("relationship_level_required", 1)
            if required_level <= relationship_level:
                available.append({
                    "id": questline_id,
                    "name": questline.get("name", ""),
                    "description": questline.get("description", "")
                })
        
        return available
    
    def get_next_beat(
        self,
        mentor_id: str,
        questline_id: str,
        completed_beats: List[str]
    ) -> Optional[Dict]:
        """Get the next beat in a questline"""
        questline = self.questlines.get(mentor_id, {}).get(questline_id)
        if not questline:
            return None
        
        for beat in questline.get("beats", []):
            beat_id = beat.get("id")
            if beat_id not in completed_beats:
                # Check if prerequisites met
                requires = beat.get("requires_choice")
                if requires and requires not in completed_beats:
                    continue
                return beat
        
        return None
    
    def get_beat_by_id(
        self,
        mentor_id: str,
        questline_id: str,
        beat_id: str
    ) -> Optional[Dict]:
        """Get a specific beat by ID"""
        questline = self.questlines.get(mentor_id, {}).get(questline_id)
        if not questline:
            return None
        
        for beat in questline.get("beats", []):
            if beat.get("id") == beat_id:
                return beat
        
        return None
    
    def get_regional_questlines(
        self,
        region_id: str,
        relationship_level: int,
        current_region_id: Optional[str] = None
    ) -> List[Dict]:
        """Get regional questlines available for a region"""
        region_questlines = self.regional_questlines.get(region_id, {})
        available = []
        
        for questline_id, questline in region_questlines.items():
            required_level = questline.get("relationship_level_required", 1)
            region_access = questline.get("region_access_required")
            
            # Check if region access requirement is met
            if region_access and current_region_id != region_access:
                continue
            
            if required_level <= relationship_level:
                available.append({
                    "id": questline_id,
                    "name": questline.get("name", ""),
                    "description": questline.get("description", ""),
                    "region_id": region_id
                })
        
        return available
    
    def get_regional_beat(
        self,
        region_id: str,
        questline_id: str,
        completed_beats: List[str]
    ) -> Optional[Dict]:
        """Get the next beat in a regional questline"""
        questline = self.regional_questlines.get(region_id, {}).get(questline_id)
        if not questline:
            return None
        
        for beat in questline.get("beats", []):
            beat_id = beat.get("id")
            if beat_id not in completed_beats:
                # Check if prerequisites met
                requires = beat.get("requires_choice")
                if requires and requires not in completed_beats:
                    continue
                return beat
        
        return None
    
    def get_multi_mentor_questlines(
        self,
        relationships: Dict[str, int],  # mentor_id -> relationship_level
        completed_questlines: List[str] = None
    ) -> List[Dict]:
        """Get available multi-mentor questlines based on relationships"""
        if completed_questlines is None:
            completed_questlines = []
        
        available = []
        
        for questline_id, questline in self.multi_mentor_questlines.items():
            # Skip if already completed
            if questline_id in completed_questlines:
                continue
            
            # Check if all required mentors are available at required level
            mentors_required = questline.get("mentors_required", [])
            required_level = questline.get("relationship_level_required", 1)
            
            all_mentors_available = all(
                relationships.get(mentor_id, 0) >= required_level
                for mentor_id in mentors_required
            )
            
            # Check dependencies
            dependencies = questline.get("dependencies", [])
            dependencies_met = all(
                dep in completed_questlines for dep in dependencies
            )
            
            if all_mentors_available and dependencies_met:
                available.append({
                    "id": questline_id,
                    "name": questline.get("name", ""),
                    "description": questline.get("description", ""),
                    "mentors_required": mentors_required,
                    "relationship_level_required": required_level
                })
        
        return available
    
    def get_multi_mentor_beat(
        self,
        questline_id: str,
        completed_beats: List[str],
        current_mentor_id: Optional[str] = None
    ) -> Optional[Dict]:
        """Get the next beat in a multi-mentor questline"""
        questline = self.multi_mentor_questlines.get(questline_id)
        if not questline:
            return None
        
        beats = questline.get("beats", [])
        
        # Filter beats by current mentor if specified
        if current_mentor_id:
            beats = [b for b in beats if b.get("mentor_id") == current_mentor_id]
        
        for beat in beats:
            beat_id = beat.get("id")
            if beat_id not in completed_beats:
                # Check if prerequisites met
                requires = beat.get("requires_choice")
                if requires:
                    if isinstance(requires, list):
                        # Multiple prerequisites (OR logic)
                        if not any(req in completed_beats for req in requires):
                            continue
                    elif requires not in completed_beats:
                        continue
                
                return beat
        
        return None
    
    def get_questline_dependencies(
        self,
        questline_id: str
    ) -> List[str]:
        """Get dependencies for a questline"""
        # Check multi-mentor questlines
        questline = self.multi_mentor_questlines.get(questline_id)
        if questline:
            return questline.get("dependencies", [])
        
        return []
    
    def get_branching_options(
        self,
        questline_id: str,
        beat_id: str
    ) -> List[Dict]:
        """Get branching options for a beat"""
        questline = self.multi_mentor_questlines.get(questline_id)
        if not questline:
            return []
        
        beat = None
        for b in questline.get("beats", []):
            if b.get("id") == beat_id:
                beat = b
                break
        
        if not beat or not beat.get("branching"):
            return []
        
        # Get next beats that this beat unlocks
        unlocks = beat.get("unlocks_next", [])
        branches = []
        
        for next_beat_id in unlocks:
            for b in questline.get("beats", []):
                if b.get("id") == next_beat_id:
                    branches.append({
                        "beat_id": next_beat_id,
                        "mentor_id": b.get("mentor_id"),
                        "context": b.get("context"),
                        "description": b.get("mentor_message_template", "")[:100]  # Preview
                    })
                    break
        
        return branches
