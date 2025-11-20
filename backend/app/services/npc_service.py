from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.npc_repo import NPCRepository, NPCRelationshipRepository, NPCInteractionRepository
from uuid import UUID
from datetime import datetime


class NPCService:
    def __init__(
        self,
        npc_repo: NPCRepository,
        relationship_repo: NPCRelationshipRepository,
        interaction_repo: NPCInteractionRepository,
        llm_service: Optional[LLMService] = None
    ):
        self.npc_repo = npc_repo
        self.relationship_repo = relationship_repo
        self.interaction_repo = interaction_repo
        self.llm_service = llm_service
    
    async def simulate_npc_dialogue(
        self,
        session_id: UUID,
        npc1_id: UUID,
        npc2_id: UUID,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Simulate a dialogue between two NPCs"""
        npc1 = await self.npc_repo.get_npc_by_id(npc1_id)
        npc2 = await self.npc_repo.get_npc_by_id(npc2_id)
        
        if not npc1 or not npc2:
            raise ValueError("One or both NPCs not found")
        
        # Get relationship between NPCs
        relationship = await self.relationship_repo.get_relationship(npc1_id, npc2_id)
        
        # Generate dialogue using LLM if available
        dialogue_text = None
        if self.llm_service:
            try:
                dialogue_text = await self.llm_service.generate_npc_dialogue(
                    npc1_data={
                        "name": npc1.name,
                        "type": npc1.npc_type,
                        "personality": npc1.personality
                    },
                    npc2_data={
                        "name": npc2.name,
                        "type": npc2.npc_type,
                        "personality": npc2.personality
                    },
                    relationship=relationship.relationship_type if relationship else "neutral",
                    context=context or {}
                )
            except Exception as e:
                # Fallback dialogue
                dialogue_text = f"{npc1.name} and {npc2.name} exchange words."
        
        # Create interaction record
        interaction = await self.interaction_repo.create_interaction(
            session_id=session_id,
            npc_id=npc1_id,
            interaction_type="dialogue",
            interaction_data={
                "dialogue_text": dialogue_text,
                "npc1_id": str(npc1_id),
                "npc2_id": str(npc2_id),
                "context": context or {}
            },
            participants=[npc1_id, npc2_id]
        )
        
        # Update relationship if dialogue affects it
        if relationship and dialogue_text:
            # Simple relationship update based on dialogue tone
            # Could be enhanced with LLM analysis
            pass
        
        return {
            "interaction_id": str(interaction.id),
            "npc1": {
                "id": str(npc1_id),
                "name": npc1.name
            },
            "npc2": {
                "id": str(npc2_id),
                "name": npc2.name
            },
            "dialogue": dialogue_text,
            "created_at": interaction.created_at.isoformat() if interaction.created_at else None
        }
    
    async def get_relationship_network(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Get the complete relationship network for all NPCs"""
        npcs = await self.npc_repo.get_all_npcs(session_id)
        relationships = []
        
        for npc in npcs:
            npc_relationships = await self.relationship_repo.get_npc_relationships(npc.id)
            for rel in npc_relationships:
                # Determine which is the other NPC
                other_npc_id = rel.other_npc_id if rel.npc_id == npc.id else rel.npc_id
                other_npc = await self.npc_repo.get_npc_by_id(other_npc_id)
                
                if other_npc:
                    relationships.append({
                        "npc1": {
                            "id": str(npc.id),
                            "name": npc.name,
                            "type": npc.npc_type
                        },
                        "npc2": {
                            "id": str(other_npc.id),
                            "name": other_npc.name,
                            "type": other_npc.npc_type
                        },
                        "relationship_type": rel.relationship_type,
                        "relationship_level": rel.relationship_level,
                        "relationship_data": rel.relationship_data
                    })
        
        return {
            "npcs": [
                {
                    "id": str(npc.id),
                    "npc_id": npc.npc_id,
                    "name": npc.name,
                    "type": npc.npc_type,
                    "region_id": npc.region_id
                }
                for npc in npcs
            ],
            "relationships": relationships,
            "total_npcs": len(npcs),
            "total_relationships": len(relationships)
        }
    
    async def create_npc(
        self,
        session_id: UUID,
        npc_id: str,
        name: str,
        npc_type: str,
        region_id: Optional[str] = None,
        location_id: Optional[str] = None,
        personality: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new NPC"""
        npc = await self.npc_repo.create_npc(
            session_id=session_id,
            npc_id=npc_id,
            name=name,
            npc_type=npc_type,
            region_id=region_id,
            location_id=location_id,
            personality=personality or {}
        )
        
        return {
            "id": str(npc.id),
            "npc_id": npc.npc_id,
            "name": npc.name,
            "type": npc.npc_type,
            "region_id": npc.region_id,
            "location_id": npc.location_id
        }
    
    async def get_npcs(
        self,
        session_id: UUID,
        region_id: Optional[str] = None,
        npc_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get all NPCs for a session"""
        npcs = await self.npc_repo.get_all_npcs(session_id, region_id, npc_type)
        
        return {
            "npcs": [
                {
                    "id": str(npc.id),
                    "npc_id": npc.npc_id,
                    "name": npc.name,
                    "type": npc.npc_type,
                    "region_id": npc.region_id,
                    "location_id": npc.location_id,
                    "personality": npc.personality,
                    "state": npc.state
                }
                for npc in npcs
            ],
            "total": len(npcs)
        }

