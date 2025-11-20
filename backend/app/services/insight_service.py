from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.insight_repo import InsightRepository
from app.database.repositories.choice_repo import ChoiceRepository
from uuid import UUID


class InsightService:
    def __init__(
        self,
        insight_repo: InsightRepository,
        choice_repo: ChoiceRepository,
        llm_service: LLMService
    ):
        self.insight_repo = insight_repo
        self.choice_repo = choice_repo
        self.llm_service = llm_service
    
    async def generate_insights(
        self,
        session_id: UUID,
        insight_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate insights for a session"""
        if insight_types is None:
            insight_types = ["pattern", "contradiction", "growth", "alignment"]
        
        # Get choice history
        choices = await self.choice_repo.get_by_session(session_id, limit=100)
        
        if not choices:
            return {
                "insights_generated": 0,
                "insights": []
            }
        
        # Prepare choice data for LLM
        choice_data = [
            {
                "choice_id": choice.choice_id,
                "choice_text": choice.choice_text,
                "choice_type": choice.choice_type,
                "context": choice.context,
                "created_at": choice.created_at.isoformat() if choice.created_at else None
            }
            for choice in choices
        ]
        
        generated_insights = []
        
        for insight_type in insight_types:
            # Analyze with LLM
            llm_response = await self.llm_service.analyze_for_insights(
                session_id=str(session_id),
                insight_type=insight_type,
                choice_data=choice_data
            )
            
            # Only create insight if confidence is above threshold
            confidence = llm_response.get("confidence", 0.0)
            if confidence >= 0.6:  # Minimum confidence threshold
                insight = await self.insight_repo.create_insight(
                    session_id=session_id,
                    insight_type=insight_type,
                    insight_text=llm_response.get("text", ""),
                    supporting_data=llm_response.get("supporting_data", {}),
                    tags=llm_response.get("tags", []),
                    confidence_score=confidence
                )
                
                generated_insights.append({
                    "id": str(insight.id),
                    "insight_type": insight.insight_type,
                    "insight_text": insight.insight_text,
                    "supporting_data": insight.supporting_data,
                    "tags": insight.tags,
                    "confidence_score": insight.confidence_score,
                    "generated_at": insight.generated_at.isoformat() if insight.generated_at else None
                })
        
        return {
            "insights_generated": len(generated_insights),
            "insights": generated_insights
        }
    
    async def get_insights(
        self,
        session_id: UUID,
        insight_type: Optional[str] = None,
        viewed: Optional[bool] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get insights for a session"""
        insights = await self.insight_repo.get_insights(
            session_id=session_id,
            insight_type=insight_type,
            viewed=viewed,
            limit=limit,
            offset=offset
        )
        
        unviewed_count = await self.insight_repo.count_unviewed(session_id)
        
        return {
            "insights": [
                {
                    "id": str(insight.id),
                    "insight_type": insight.insight_type,
                    "insight_text": insight.insight_text,
                    "supporting_data": insight.supporting_data,
                    "tags": insight.tags,
                    "confidence_score": insight.confidence_score,
                    "generated_at": insight.generated_at.isoformat() if insight.generated_at else None,
                    "viewed_at": insight.viewed_at.isoformat() if insight.viewed_at else None
                }
                for insight in insights
            ],
            "unviewed_count": unviewed_count
        }
    
    async def mark_insight_viewed(
        self,
        session_id: UUID,
        insight_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """Mark an insight as viewed"""
        insight = await self.insight_repo.get_insight(insight_id)
        if not insight or insight.session_id != session_id:
            return None
        
        viewed_insight = await self.insight_repo.mark_viewed(insight_id)
        if not viewed_insight:
            return None
        
        return {
            "id": str(viewed_insight.id),
            "insight_type": viewed_insight.insight_type,
            "insight_text": viewed_insight.insight_text,
            "supporting_data": viewed_insight.supporting_data,
            "tags": viewed_insight.tags,
            "confidence_score": viewed_insight.confidence_score,
            "generated_at": viewed_insight.generated_at.isoformat() if viewed_insight.generated_at else None,
            "viewed_at": viewed_insight.viewed_at.isoformat() if viewed_insight.viewed_at else None
        }

