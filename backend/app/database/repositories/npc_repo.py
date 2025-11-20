from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_, func
from app.models.npc import NPC, NPCRelationship, NPCInteraction
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class NPCRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_npc(
        self,
        session_id: uuid.UUID,
        npc_id: str,
        name: str,
        npc_type: str,
        region_id: Optional[str] = None,
        location_id: Optional[str] = None,
        personality: Optional[Dict[str, Any]] = None,
        state: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> NPC:
        """Create a new NPC"""
        npc = NPC(
            id=uuid.uuid4(),
            session_id=session_id,
            npc_id=npc_id,
            name=name,
            npc_type=npc_type,
            region_id=region_id,
            location_id=location_id,
            personality=personality or {},
            state=state or {},
            npc_metadata=metadata or {}
        )
        self.session.add(npc)
        await self.session.commit()
        await self.session.refresh(npc)
        return npc
    
    async def get_npc_by_id(self, npc_id: uuid.UUID) -> Optional[NPC]:
        """Get an NPC by ID"""
        result = await self.session.execute(
            select(NPC).where(NPC.id == npc_id)
        )
        return result.scalar_one_or_none()
    
    async def get_npc_by_npc_id(self, session_id: uuid.UUID, npc_id: str) -> Optional[NPC]:
        """Get an NPC by npc_id string"""
        result = await self.session.execute(
            select(NPC).where(
                NPC.session_id == session_id,
                NPC.npc_id == npc_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_npcs(
        self,
        session_id: uuid.UUID,
        region_id: Optional[str] = None,
        npc_type: Optional[str] = None
    ) -> List[NPC]:
        """Get all NPCs for a session"""
        query = select(NPC).where(NPC.session_id == session_id)
        
        if region_id:
            query = query.where(NPC.region_id == region_id)
        if npc_type:
            query = query.where(NPC.npc_type == npc_type)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_npc(
        self,
        npc_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[NPC]:
        """Update an NPC"""
        npc = await self.get_npc_by_id(npc_id)
        if not npc:
            return None
        
        for key, value in updates.items():
            if hasattr(npc, key):
                setattr(npc, key, value)
        
        await self.session.commit()
        await self.session.refresh(npc)
        return npc


class NPCRelationshipRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_relationship(
        self,
        session_id: uuid.UUID,
        npc_id: uuid.UUID,
        other_npc_id: uuid.UUID,
        relationship_type: str,
        relationship_level: str = "neutral",
        relationship_data: Optional[Dict[str, Any]] = None
    ) -> NPCRelationship:
        """Create a relationship between two NPCs"""
        # Check if relationship already exists
        existing = await self.get_relationship(npc_id, other_npc_id)
        if existing:
            return existing
        
        relationship = NPCRelationship(
            id=uuid.uuid4(),
            session_id=session_id,
            npc_id=npc_id,
            other_npc_id=other_npc_id,
            relationship_type=relationship_type,
            relationship_level=relationship_level,
            relationship_data=relationship_data or {}
        )
        self.session.add(relationship)
        await self.session.commit()
        await self.session.refresh(relationship)
        return relationship
    
    async def get_relationship(
        self,
        npc_id: uuid.UUID,
        other_npc_id: uuid.UUID
    ) -> Optional[NPCRelationship]:
        """Get relationship between two NPCs"""
        result = await self.session.execute(
            select(NPCRelationship).where(
                or_(
                    (NPCRelationship.npc_id == npc_id) & (NPCRelationship.other_npc_id == other_npc_id),
                    (NPCRelationship.npc_id == other_npc_id) & (NPCRelationship.other_npc_id == npc_id)
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_npc_relationships(
        self,
        npc_id: uuid.UUID
    ) -> List[NPCRelationship]:
        """Get all relationships for an NPC"""
        result = await self.session.execute(
            select(NPCRelationship).where(
                or_(
                    NPCRelationship.npc_id == npc_id,
                    NPCRelationship.other_npc_id == npc_id
                )
            )
        )
        return list(result.scalars().all())
    
    async def update_relationship(
        self,
        relationship_id: uuid.UUID,
        updates: Dict[str, Any]
    ) -> Optional[NPCRelationship]:
        """Update a relationship"""
        result = await self.session.execute(
            select(NPCRelationship).where(NPCRelationship.id == relationship_id)
        )
        relationship = result.scalar_one_or_none()
        
        if not relationship:
            return None
        
        for key, value in updates.items():
            if hasattr(relationship, key):
                setattr(relationship, key, value)
        
        await self.session.commit()
        await self.session.refresh(relationship)
        return relationship


class NPCInteractionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_interaction(
        self,
        session_id: uuid.UUID,
        npc_id: uuid.UUID,
        interaction_type: str,
        interaction_data: Dict[str, Any],
        participants: List[uuid.UUID],
        outcome: Optional[Dict[str, Any]] = None
    ) -> NPCInteraction:
        """Create an NPC interaction"""
        interaction = NPCInteraction(
            id=uuid.uuid4(),
            session_id=session_id,
            npc_id=npc_id,
            interaction_type=interaction_type,
            interaction_data=interaction_data,
            participants=participants,
            outcome=outcome
        )
        self.session.add(interaction)
        await self.session.commit()
        await self.session.refresh(interaction)
        return interaction
    
    async def get_interactions(
        self,
        session_id: uuid.UUID,
        npc_id: Optional[uuid.UUID] = None,
        interaction_type: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[NPCInteraction]:
        """Get NPC interactions"""
        query = select(NPCInteraction).where(NPCInteraction.session_id == session_id)
        
        if npc_id:
            query = query.where(NPCInteraction.npc_id == npc_id)
        if interaction_type:
            query = query.where(NPCInteraction.interaction_type == interaction_type)
        
        query = query.order_by(desc(NPCInteraction.created_at))
        
        if limit:
            query = query.limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

