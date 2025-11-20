from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from uuid import UUID


class ReasoningService:
    def __init__(
        self,
        llm_service: LLMService
    ):
        self.llm_service = llm_service
    
    async def analyze_reasoning(
        self,
        session_id: UUID,
        reasoning_text: str,
        choice_id: Optional[str] = None,
        choice_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """Analyze free-text reasoning using LLM"""
        # Analyze with LLM
        analysis = await self.llm_service.analyze_reasoning(
            reasoning_text=reasoning_text,
            choice_id=choice_id,
            choice_text=choice_text
        )
        
        return {
            "philosophical_frameworks": analysis.get("philosophical_frameworks", []),
            "reasoning_quality": analysis.get("reasoning_quality", {}),
            "alignment_with_choice": analysis.get("alignment_with_choice", 0.0),
            "contradictions": analysis.get("contradictions", []),
            "suggestions": analysis.get("suggestions", "")
        }

