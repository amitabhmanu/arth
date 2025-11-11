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

