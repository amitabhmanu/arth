from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.region import RegionState, LocationState
from typing import Optional, List, Dict, Any
import uuid
from datetime import datetime


class RegionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        region_id: str,
        region_state: Dict[str, Any] = None,
        visual_changes: List[Dict[str, Any]] = None
    ) -> RegionState:
        """Create a new region state"""
        if region_state is None:
            region_state = {}
        if visual_changes is None:
            visual_changes = []
        
        region_state_obj = RegionState(
            id=uuid.uuid4(),
            session_id=session_id,
            region_id=region_id,
            region_state=region_state,
            visual_changes=visual_changes
        )
        self.session.add(region_state_obj)
        await self.session.commit()
        await self.session.refresh(region_state_obj)
        return region_state_obj
    
    async def get_by_region(
        self,
        session_id: uuid.UUID,
        region_id: str
    ) -> Optional[RegionState]:
        """Get region state by session and region ID"""
        result = await self.session.execute(
            select(RegionState).where(
                RegionState.session_id == session_id,
                RegionState.region_id == region_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_by_session(
        self,
        session_id: uuid.UUID
    ) -> List[RegionState]:
        """Get all region states for a session"""
        result = await self.session.execute(
            select(RegionState).where(RegionState.session_id == session_id)
        )
        return list(result.scalars().all())
    
    async def update(
        self,
        region_state_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[RegionState]:
        """Update region state"""
        region_state = await self.session.get(RegionState, region_state_id)
        if not region_state:
            return None
        
        for key, value in updates.items():
            if hasattr(region_state, key):
                setattr(region_state, key, value)
        
        await self.session.commit()
        await self.session.refresh(region_state)
        return region_state
    
    async def create_location_state(
        self,
        region_state_id: uuid.UUID,
        location_id: str,
        location_state: Dict[str, Any] = None
    ) -> LocationState:
        """Create a new location state"""
        if location_state is None:
            location_state = {}
        
        location_state_obj = LocationState(
            id=uuid.uuid4(),
            region_state_id=region_state_id,
            location_id=location_id,
            location_state=location_state
        )
        self.session.add(location_state_obj)
        await self.session.commit()
        await self.session.refresh(location_state_obj)
        return location_state_obj
    
    async def get_location_state(
        self,
        region_state_id: uuid.UUID,
        location_id: str
    ) -> Optional[LocationState]:
        """Get location state by region state and location ID"""
        result = await self.session.execute(
            select(LocationState).where(
                LocationState.region_state_id == region_state_id,
                LocationState.location_id == location_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_location_states(
        self,
        region_state_id: uuid.UUID
    ) -> List[LocationState]:
        """Get all location states for a region state"""
        result = await self.session.execute(
            select(LocationState).where(
                LocationState.region_state_id == region_state_id
            )
        )
        return list(result.scalars().all())
    
    async def update_location_state(
        self,
        location_state_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[LocationState]:
        """Update location state"""
        location_state = await self.session.get(LocationState, location_state_id)
        if not location_state:
            return None
        
        for key, value in updates.items():
            if hasattr(location_state, key):
                setattr(location_state, key, value)
        
        await self.session.commit()
        await self.session.refresh(location_state)
        return location_state

