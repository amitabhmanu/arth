from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.models.investigation_discovery import InvestigationDiscovery
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone


class InvestigationDiscoveryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        investigation_id: str,
        discovery_type: str,
        discovery_data: Optional[Dict[str, Any]] = None,
        hint_level: Optional[str] = None,
        was_successful: Optional[bool] = None
    ) -> InvestigationDiscovery:
        """Create a new discovery record"""
        discovery = InvestigationDiscovery(
            id=uuid.uuid4(),
            session_id=session_id,
            investigation_id=investigation_id,
            discovery_type=discovery_type,
            discovery_data=discovery_data or {},
            hint_level=hint_level,
            was_successful=was_successful
        )
        self.session.add(discovery)
        await self.session.commit()
        await self.session.refresh(discovery)
        return discovery
    
    async def get_by_investigation(
        self,
        session_id: uuid.UUID,
        investigation_id: str
    ) -> List[InvestigationDiscovery]:
        """Get all discovery records for an investigation"""
        result = await self.session.execute(
            select(InvestigationDiscovery).where(
                InvestigationDiscovery.session_id == session_id,
                InvestigationDiscovery.investigation_id == investigation_id
            ).order_by(desc(InvestigationDiscovery.created_at))
        )
        return list(result.scalars().all())
    
    async def get_hints_received(
        self,
        session_id: uuid.UUID,
        investigation_id: str
    ) -> List[InvestigationDiscovery]:
        """Get all hints received for an investigation"""
        result = await self.session.execute(
            select(InvestigationDiscovery).where(
                InvestigationDiscovery.session_id == session_id,
                InvestigationDiscovery.investigation_id == investigation_id,
                InvestigationDiscovery.discovery_type == 'hint'
            ).order_by(desc(InvestigationDiscovery.created_at))
        )
        return list(result.scalars().all())
    
    async def count_discovery_attempts(
        self,
        session_id: uuid.UUID,
        investigation_id: str
    ) -> int:
        """Count discovery attempts for an investigation"""
        result = await self.session.execute(
            select(func.count(InvestigationDiscovery.id)).where(
                InvestigationDiscovery.session_id == session_id,
                InvestigationDiscovery.investigation_id == investigation_id,
                InvestigationDiscovery.discovery_type == 'attempt'
            )
        )
        return result.scalar() or 0
    
    async def mark_successful(
        self,
        discovery_id: uuid.UUID
    ) -> Optional[InvestigationDiscovery]:
        """Mark a discovery record as successful"""
        discovery = await self.session.get(InvestigationDiscovery, discovery_id)
        if not discovery:
            return None
        
        discovery.was_successful = True
        await self.session.commit()
        await self.session.refresh(discovery)
        return discovery

