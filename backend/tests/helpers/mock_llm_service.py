"""
Mock LLM Service for testing Phase 4 features
Provides realistic mock responses for journal generation, insights, reasoning analysis, and synthesis
"""
from typing import Dict, List, Any, Optional
from unittest.mock import AsyncMock, MagicMock
from app.services.llm_service import LLMService


class MockLLMService:
    """Mock LLM Service that returns predictable responses for testing"""
    
    def __init__(self):
        self.client = MagicMock()
        self.cache_enabled = False
        self.cache = {}
    
    async def generate_journal_entry(
        self,
        trigger: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Mock journal entry generation"""
        mentor_id = context.get("mentor_id", "unknown")
        relationship_level = context.get("relationship_level", 1)
        
        if trigger == "dialogue_moment":
            title = f"Reflection on {mentor_id.capitalize()}"
            content = f"After reaching relationship level {relationship_level} with {mentor_id}, I find myself reflecting on the teachings and their impact on my journey."
            tags = ["dialogue", mentor_id, f"level_{relationship_level}"]
        elif trigger == "choice_made":
            title = "A Moment of Decision"
            content = f"I made a choice that reflects my values. This moment will shape my path forward."
            tags = ["choice", "reflection"]
        else:
            title = "Journal Entry"
            content = "A significant moment in my journey."
            tags = ["general"]
        
        return {
            "title": title,
            "content": content,
            "tags": tags
        }
    
    async def analyze_for_insights(
        self,
        choices: List[Dict[str, Any]],
        profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Mock insight generation"""
        # Simple pattern detection
        if len(choices) >= 3:
            contexts = [c.get("context", "unknown") for c in choices[-3:]]
            if len(set(contexts)) == 1:
                return {
                    "insights": [
                        {
                            "insight_type": "pattern",
                            "insight_text": f"You consistently engage with {contexts[0]}",
                            "supporting_data": {"choice_count": len(choices), "context": contexts[0]},
                            "tags": ["pattern", contexts[0]],
                            "confidence_score": 0.8
                        }
                    ]
                }
        
        return {"insights": []}
    
    async def analyze_reasoning(
        self,
        reasoning_text: str,
        choice_id: Optional[str] = None,
        choice_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """Mock reasoning analysis"""
        # Simple analysis based on keywords
        frameworks = []
        if "virtue" in reasoning_text.lower() or "duty" in reasoning_text.lower():
            frameworks.append("stoicism")
        if "suffering" in reasoning_text.lower() or "attachment" in reasoning_text.lower():
            frameworks.append("buddhism")
        if "meaning" in reasoning_text.lower() or "authentic" in reasoning_text.lower():
            frameworks.append("existentialism")
        if "community" in reasoning_text.lower() or "harmony" in reasoning_text.lower():
            frameworks.append("confucianism")
        
        if not frameworks:
            frameworks = ["general"]
        
        return {
            "philosophical_frameworks": frameworks,
            "reasoning_quality": {
                "clarity": 0.7,
                "depth": 0.6,
                "coherence": 0.8
            },
            "alignment_with_choice": 0.75,
            "contradictions": [],
            "suggestions": "Consider exploring the relationship between your reasoning and your actions."
        }
    
    async def generate_synthesis_crisis(
        self,
        relationships: Dict[str, Any],
        profile: Dict[str, Any],
        choices: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Mock synthesis crisis generation"""
        return {
            "crisis_id": "conflicting_duties",
            "crisis_type": "duty_conflict",
            "crisis_state": {
                "situation": "A village needs immediate help, but you've made a promise to meet a mentor at a specific time."
            },
            "conflicting_philosophies": [
                {
                    "philosophy": "stoicism",
                    "mentor_id": "marcus",
                    "position": "Maintain your commitments and act with virtue"
                },
                {
                    "philosophy": "buddhism",
                    "mentor_id": "kenji",
                    "position": "Help others without attachment to outcomes"
                }
            ]
        }
    
    async def generate_dialogue(
        self,
        mentor_id: str,
        player_input: str,
        context: str,
        conversation_history: List[Dict],
        relationship_level: int = 1,
        understanding: int = 0,
        trust: int = 0,
        cross_mentor_context: Optional[Dict[str, str]] = None,
        region_context: Optional[Dict[str, Any]] = None,
        world_state_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Mock dialogue generation"""
        mentor_names = {
            "marcus": "Marcus",
            "kenji": "Kenji",
            "sage": "Sage",
            "lin": "Lin"
        }
        mentor_name = mentor_names.get(mentor_id, mentor_id)
        
        return {
            "mentor_message": f"{mentor_name} responds thoughtfully to your input.",
            "options": [
                {"id": "opt1", "text": "Continue the conversation"},
                {"id": "opt2", "text": "Ask a question"},
                {"id": "opt3", "text": "Reflect on what was said"}
            ],
            "metadata": {
                "fallback": False,
                "relationship_level": relationship_level
            }
        }
    
    async def generate_more_options(
        self,
        mentor_id: str,
        mentor_message: str,
        existing_options: List[Dict],
        conversation_history: List[Dict]
    ) -> List[Dict]:
        """Mock more options generation"""
        return [
            {"id": "opt4", "text": "Explore a different topic"},
            {"id": "opt5", "text": "Share a personal experience"}
        ]


def create_mock_llm_service() -> MockLLMService:
    """Factory function to create a mock LLM service"""
    return MockLLMService()


def patch_llm_service(service_instance: Any, mock_llm: MockLLMService):
    """Patch an LLM service instance with mock methods"""
    service_instance.generate_journal_entry = AsyncMock(side_effect=mock_llm.generate_journal_entry)
    service_instance.analyze_for_insights = AsyncMock(side_effect=mock_llm.analyze_for_insights)
    service_instance.analyze_reasoning = AsyncMock(side_effect=mock_llm.analyze_reasoning)
    service_instance.generate_synthesis_crisis = AsyncMock(side_effect=mock_llm.generate_synthesis_crisis)
    service_instance.generate_dialogue = AsyncMock(side_effect=mock_llm.generate_dialogue)
    service_instance.generate_more_options = AsyncMock(side_effect=mock_llm.generate_more_options)
    return service_instance

