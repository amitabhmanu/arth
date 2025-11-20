from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, nullslast
from app.models.synthesis import SynthesisCrisis
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class SynthesisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_crisis(
        self,
        session_id: uuid.UUID,
        crisis_id: str,
        crisis_type: str,
        crisis_state: Dict[str, Any],
        conflicting_philosophies: List[Dict[str, Any]]
    ) -> SynthesisCrisis:
        """Create a new synthesis crisis"""
        crisis = SynthesisCrisis(
            id=uuid.uuid4(),
            session_id=session_id,
            crisis_id=crisis_id,
            crisis_type=crisis_type,
            crisis_state=crisis_state,
            conflicting_philosophies=conflicting_philosophies
        )
        self.session.add(crisis)
        await self.session.commit()
        await self.session.refresh(crisis)
        return crisis
    
    async def get_crisis(self, crisis_id: uuid.UUID) -> Optional[SynthesisCrisis]:
        """Get a synthesis crisis by ID"""
        result = await self.session.execute(
            select(SynthesisCrisis).where(SynthesisCrisis.id == crisis_id)
        )
        return result.scalar_one_or_none()
    
    async def get_crises(
        self,
        session_id: uuid.UUID,
        resolved: Optional[bool] = None
    ) -> List[SynthesisCrisis]:
        """Get synthesis crises for a session"""
        query = select(SynthesisCrisis).where(
            SynthesisCrisis.session_id == session_id
        )
        
        if resolved is not None:
            if resolved:
                query = query.where(SynthesisCrisis.resolved_at.isnot(None))
            else:
                query = query.where(SynthesisCrisis.resolved_at.is_(None))
        
        # Order by triggered_at, handling None values by putting them last
        query = query.order_by(nullslast(desc(SynthesisCrisis.triggered_at)))
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def resolve_crisis(
        self,
        crisis_id: uuid.UUID,
        player_resolution: Dict[str, Any]
    ) -> Optional[SynthesisCrisis]:
        """Resolve a synthesis crisis"""
        crisis = await self.get_crisis(crisis_id)
        if not crisis:
            return None
        
        crisis.player_resolution = player_resolution
        crisis.resolved_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(crisis)
        return crisis
    
    async def get_active_crisis(
        self,
        session_id: uuid.UUID,
        crisis_id: Optional[str] = None
    ) -> Optional[SynthesisCrisis]:
        """Get an active (unresolved) crisis"""
        query = select(SynthesisCrisis).where(
            SynthesisCrisis.session_id == session_id,
            SynthesisCrisis.resolved_at.is_(None)
        )
        
        if crisis_id:
            query = query.where(SynthesisCrisis.crisis_id == crisis_id)
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

