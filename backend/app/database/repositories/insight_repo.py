from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.insight import Insight
from typing import List, Optional, Dict, Any
import uuid


class InsightRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_insight(
        self,
        session_id: uuid.UUID,
        insight_type: str,
        insight_text: str,
        supporting_data: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        confidence_score: Optional[float] = None
    ) -> Insight:
        """Create a new insight"""
        if supporting_data is None:
            supporting_data = {}
        if tags is None:
            tags = []
        
        insight = Insight(
            id=uuid.uuid4(),
            session_id=session_id,
            insight_type=insight_type,
            insight_text=insight_text,
            supporting_data=supporting_data,
            tags=tags,
            confidence_score=confidence_score
        )
        self.session.add(insight)
        await self.session.commit()
        await self.session.refresh(insight)
        return insight
    
    async def get_insight(self, insight_id: uuid.UUID) -> Optional[Insight]:
        """Get an insight by ID"""
        result = await self.session.execute(
            select(Insight).where(Insight.id == insight_id)
        )
        return result.scalar_one_or_none()
    
    async def get_insights(
        self,
        session_id: uuid.UUID,
        insight_type: Optional[str] = None,
        viewed: Optional[bool] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Insight]:
        """Get insights for a session"""
        query = select(Insight).where(
            Insight.session_id == session_id
        )
        
        if insight_type:
            query = query.where(Insight.insight_type == insight_type)
        
        if viewed is not None:
            if viewed:
                query = query.where(Insight.viewed_at.isnot(None))
            else:
                query = query.where(Insight.viewed_at.is_(None))
        
        query = query.order_by(desc(Insight.generated_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def mark_viewed(self, insight_id: uuid.UUID) -> Optional[Insight]:
        """Mark an insight as viewed"""
        insight = await self.get_insight(insight_id)
        if not insight:
            return None
        
        from datetime import datetime
        insight.viewed_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(insight)
        return insight
    
    async def count_unviewed(self, session_id: uuid.UUID) -> int:
        """Count unviewed insights for a session"""
        from sqlalchemy import func
        result = await self.session.execute(
            select(func.count(Insight.id)).where(
                Insight.session_id == session_id,
                Insight.viewed_at.is_(None)
            )
        )
        return result.scalar() or 0

