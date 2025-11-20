from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.pattern_analysis import PatternAnalysis
from typing import List, Optional, Dict, Any
import uuid


class PatternAnalysisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_or_update_analysis(
        self,
        session_id: uuid.UUID,
        pattern_type: str,
        pattern_data: Dict[str, Any],
        visualization_data: Optional[Dict[str, Any]] = None
    ) -> PatternAnalysis:
        """Create or update a pattern analysis"""
        if visualization_data is None:
            visualization_data = {}
        
        # Check if analysis already exists
        existing = await self.get_analysis(session_id, pattern_type)
        
        if existing:
            existing.pattern_data = pattern_data
            existing.visualization_data = visualization_data
            await self.session.commit()
            await self.session.refresh(existing)
            return existing
        
        analysis = PatternAnalysis(
            id=uuid.uuid4(),
            session_id=session_id,
            pattern_type=pattern_type,
            pattern_data=pattern_data,
            visualization_data=visualization_data
        )
        self.session.add(analysis)
        await self.session.commit()
        await self.session.refresh(analysis)
        return analysis
    
    async def get_analysis(
        self,
        session_id: uuid.UUID,
        pattern_type: str
    ) -> Optional[PatternAnalysis]:
        """Get a pattern analysis by session and type"""
        result = await self.session.execute(
            select(PatternAnalysis).where(
                PatternAnalysis.session_id == session_id,
                PatternAnalysis.pattern_type == pattern_type
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_analyses(
        self,
        session_id: uuid.UUID
    ) -> List[PatternAnalysis]:
        """Get all pattern analyses for a session"""
        result = await self.session.execute(
            select(PatternAnalysis).where(
                PatternAnalysis.session_id == session_id
            )
        )
        return list(result.scalars().all())

