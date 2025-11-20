from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, nullslast, and_
from app.models.philosophical_investigation import PhilosophicalInvestigation, InvestigationProgress
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class InvestigationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_investigation(
        self,
        session_id: uuid.UUID,
        investigation_id: str,
        current_stage: int = 1,
        player_insights: Optional[Dict[str, Any]] = None,
        investigation_metadata: Optional[Dict[str, Any]] = None
    ) -> PhilosophicalInvestigation:
        """Create a new philosophical investigation"""
        investigation = PhilosophicalInvestigation(
            id=uuid.uuid4(),
            session_id=session_id,
            investigation_id=investigation_id,
            current_stage=current_stage,
            player_insights=player_insights or {},
            investigation_metadata=investigation_metadata or {}
        )
        self.session.add(investigation)
        await self.session.commit()
        await self.session.refresh(investigation)
        return investigation
    
    async def get_investigation(
        self,
        investigation_id: uuid.UUID
    ) -> Optional[PhilosophicalInvestigation]:
        """Get an investigation by ID"""
        result = await self.session.execute(
            select(PhilosophicalInvestigation).where(
                PhilosophicalInvestigation.id == investigation_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_investigation_by_session_and_id(
        self,
        session_id: uuid.UUID,
        investigation_id: str
    ) -> Optional[PhilosophicalInvestigation]:
        """Get an investigation by session ID and investigation ID string"""
        result = await self.session.execute(
            select(PhilosophicalInvestigation).where(
                and_(
                    PhilosophicalInvestigation.session_id == session_id,
                    PhilosophicalInvestigation.investigation_id == investigation_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_investigations(
        self,
        session_id: uuid.UUID,
        completed: Optional[bool] = None
    ) -> List[PhilosophicalInvestigation]:
        """Get all investigations for a session"""
        query = select(PhilosophicalInvestigation).where(
            PhilosophicalInvestigation.session_id == session_id
        )
        
        if completed is not None:
            if completed:
                query = query.where(PhilosophicalInvestigation.completed_at.isnot(None))
            else:
                query = query.where(PhilosophicalInvestigation.completed_at.is_(None))
        
        query = query.order_by(nullslast(desc(PhilosophicalInvestigation.discovered_at)))
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_investigation(
        self,
        investigation_id: uuid.UUID,
        current_stage: Optional[int] = None,
        player_insights: Optional[Dict[str, Any]] = None,
        investigation_metadata: Optional[Dict[str, Any]] = None,
        completed: bool = False
    ) -> Optional[PhilosophicalInvestigation]:
        """Update an investigation"""
        investigation = await self.get_investigation(investigation_id)
        if not investigation:
            return None
        
        if current_stage is not None:
            investigation.current_stage = current_stage
        
        if player_insights is not None:
            investigation.player_insights = player_insights
        
        if investigation_metadata is not None:
            investigation.investigation_metadata = investigation_metadata
        
        if completed:
            investigation.completed_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(investigation)
        return investigation
    
    async def create_progress(
        self,
        investigation_id: uuid.UUID,
        stage_number: int,
        player_responses: Optional[List[Any]] = None,
        mentor_perspectives_viewed: Optional[List[str]] = None,
        stage_metadata: Optional[Dict[str, Any]] = None
    ) -> InvestigationProgress:
        """Create progress record for an investigation stage"""
        progress = InvestigationProgress(
            id=uuid.uuid4(),
            investigation_id=investigation_id,
            stage_number=stage_number,
            player_responses=player_responses or [],
            mentor_perspectives_viewed=mentor_perspectives_viewed or [],
            stage_metadata=stage_metadata or {}
        )
        self.session.add(progress)
        await self.session.commit()
        await self.session.refresh(progress)
        return progress
    
    async def get_progress(
        self,
        investigation_id: uuid.UUID,
        stage_number: Optional[int] = None
    ) -> List[InvestigationProgress]:
        """Get progress records for an investigation"""
        query = select(InvestigationProgress).where(
            InvestigationProgress.investigation_id == investigation_id
        )
        
        if stage_number is not None:
            query = query.where(InvestigationProgress.stage_number == stage_number)
        
        query = query.order_by(InvestigationProgress.stage_number)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_progress(
        self,
        progress_id: uuid.UUID,
        player_responses: Optional[List[Any]] = None,
        mentor_perspectives_viewed: Optional[List[str]] = None,
        stage_metadata: Optional[Dict[str, Any]] = None,
        completed: bool = False
    ) -> Optional[InvestigationProgress]:
        """Update a progress record"""
        result = await self.session.execute(
            select(InvestigationProgress).where(
                InvestigationProgress.id == progress_id
            )
        )
        progress = result.scalar_one_or_none()
        
        if not progress:
            return None
        
        if player_responses is not None:
            progress.player_responses = player_responses
        
        if mentor_perspectives_viewed is not None:
            progress.mentor_perspectives_viewed = mentor_perspectives_viewed
        
        if stage_metadata is not None:
            progress.stage_metadata = stage_metadata
        
        if completed:
            progress.completed_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(progress)
        return progress

