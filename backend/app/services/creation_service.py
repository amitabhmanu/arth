from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.creation_repo import CreationRepository
from uuid import UUID
from datetime import datetime


class CreationService:
    def __init__(
        self,
        creation_repo: CreationRepository,
        llm_service: Optional[LLMService] = None
    ):
        self.creation_repo = creation_repo
        self.llm_service = llm_service
    
    async def create_creation(
        self,
        session_id: UUID,
        creation_type: str,
        title: str,
        description: str,
        content: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new creation"""
        # Validate creation type
        valid_types = ['art', 'writing', 'structure', 'teaching', 'garden', 'music']
        if creation_type not in valid_types:
            raise ValueError(f"Invalid creation type. Must be one of: {valid_types}")
        
        # Generate enhanced description using LLM if available
        enhanced_description = description
        if self.llm_service:
            try:
                llm_response = await self.llm_service.generate_creation_description(
                    creation_data={
                        "type": creation_type,
                        "title": title,
                        "description": description
                    },
                    context={}
                )
                if llm_response and llm_response.get("description"):
                    enhanced_description = llm_response["description"]
            except Exception as e:
                # Fallback to original description if LLM fails
                pass
        
        # Create creation
        creation = await self.creation_repo.create(
            session_id=session_id,
            creation_type=creation_type,
            title=title,
            description=enhanced_description,
            content=content or {},
            metadata=metadata or {}
        )
        
        return {
            "id": str(creation.id),
            "creation_type": creation.creation_type,
            "title": creation.title,
            "description": creation.description,
            "content": creation.content,
            "metadata": creation.creation_metadata,
            "impact_score": creation.impact_score,
            "released": creation.released,
            "collaborators": list(creation.collaborators) if hasattr(creation, 'collaborators') and creation.collaborators else [],
            "contributions": dict(creation.contributions) if hasattr(creation, 'contributions') and creation.contributions else {},
            "version": creation.version if hasattr(creation, 'version') else "1.0",
            "evolution_data": dict(creation.evolution_data) if hasattr(creation, 'evolution_data') and creation.evolution_data else {},
            "created_at": creation.created_at.isoformat() if creation.created_at else None
        }
    
    async def get_creations(
        self,
        session_id: UUID,
        type_filter: Optional[str] = None,
        released: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get all creations for a session"""
        creations = await self.creation_repo.get_all_by_session(
            session_id=session_id,
            creation_type=type_filter,
            released=released,
            limit=limit,
            offset=offset
        )
        
        return {
            "creations": [
                {
                    "id": str(c.id),
                    "creation_type": c.creation_type,
                    "title": c.title,
                    "description": c.description,
                    "content": c.content,
                    "metadata": c.creation_metadata,
                    "impact_score": c.impact_score,
                    "released": c.released,
                    "released_at": c.released_at.isoformat() if c.released_at else None,
                    "collaborators": list(c.collaborators) if hasattr(c, 'collaborators') and c.collaborators else [],
                    "contributions": dict(c.contributions) if hasattr(c, 'contributions') and c.contributions else {},
                    "version": c.version if hasattr(c, 'version') else "1.0",
                    "evolution_data": dict(c.evolution_data) if hasattr(c, 'evolution_data') and c.evolution_data else {},
                    "created_at": c.created_at.isoformat() if c.created_at else None
                }
                for c in creations
            ],
            "total": len(creations)
        }
    
    async def update_creation(
        self,
        creation_id: UUID,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a creation"""
        creation = await self.creation_repo.update(creation_id, updates)
        if not creation:
            raise ValueError("Creation not found")
        
        return {
            "id": str(creation.id),
            "creation_type": creation.creation_type,
            "title": creation.title,
            "description": creation.description,
            "content": creation.content,
            "metadata": creation.creation_metadata,
            "impact_score": creation.impact_score,
            "released": creation.released,
            "collaborators": list(creation.collaborators) if hasattr(creation, 'collaborators') and creation.collaborators else [],
            "contributions": dict(creation.contributions) if hasattr(creation, 'contributions') and creation.contributions else {},
            "version": creation.version if hasattr(creation, 'version') else "1.0",
            "evolution_data": dict(creation.evolution_data) if hasattr(creation, 'evolution_data') and creation.evolution_data else {},
            "updated_at": creation.updated_at.isoformat() if creation.updated_at else None
        }
    
    async def calculate_impact(
        self,
        creation_id: UUID
    ) -> Dict[str, Any]:
        """Calculate and update the impact score for a creation"""
        # Get all impacts
        impacts = await self.creation_repo.get_impacts(creation_id)
        
        # Calculate score
        impact_score = await self.creation_repo.calculate_impact_score(creation_id)
        
        # Analyze impacts using LLM if available
        impact_analysis = None
        if self.llm_service and impacts:
            try:
                impact_analysis = await self.llm_service.analyze_creation_impact(
                    creation_id=str(creation_id),
                    npc_interactions=[
                        {
                            "npc_id": i.npc_id,
                            "impact_type": i.impact_type,
                            "impact_data": i.impact_data
                        }
                        for i in impacts
                    ]
                )
            except Exception as e:
                # Fallback if LLM fails
                pass
        
        return {
            "creation_id": str(creation_id),
            "impact_score": impact_score,
            "impacts_count": len(impacts),
            "impact_analysis": impact_analysis,
            "recent_impacts": [
                {
                    "npc_id": i.npc_id,
                    "impact_type": i.impact_type,
                    "created_at": i.created_at.isoformat() if i.created_at else None
                }
                for i in impacts[-5:]  # Last 5 impacts
            ]
        }
    
    async def track_mutation(
        self,
        creation_id: UUID,
        npc_id: str,
        mutation_description: str,
        mutation_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Track how an NPC has interpreted or changed a creation.
        This represents the mutation of the creation over time.
        """
        # Add impact record
        impact = await self.creation_repo.add_impact(
            creation_id=creation_id,
            impact_type="modified",
            impact_data={
                "npc_id": npc_id,
                "mutation_description": mutation_description,
                "mutation_data": mutation_data or {}
            },
            npc_id=npc_id
        )
        
        # Recalculate impact score
        await self.creation_repo.calculate_impact_score(creation_id)
        
        return {
            "impact_id": str(impact.id),
            "mutation_description": mutation_description,
            "created_at": impact.created_at.isoformat() if impact.created_at else None
        }
    
    async def release_creation(
        self,
        creation_id: UUID
    ) -> Dict[str, Any]:
        """Release a creation to the world"""
        creation = await self.creation_repo.release(creation_id)
        if not creation:
            raise ValueError("Creation not found")
        
        return {
            "id": str(creation.id),
            "title": creation.title,
            "released": creation.released,
            "released_at": creation.released_at.isoformat() if creation.released_at else None,
            "message": "Creation released to the world. NPCs may now interact with it."
        }
    
    async def add_collaborator(
        self,
        creation_id: UUID,
        collaborator_id: str,
        collaborator_type: str = "mentor",  # 'mentor' or 'npc'
        contribution_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add a collaborator to a creation"""
        creation = await self.creation_repo.get_by_id(creation_id)
        if not creation:
            raise ValueError("Creation not found")
        
        # Get current collaborators and contributions
        collaborators = list(creation.collaborators) if creation.collaborators else []
        contributions = dict(creation.contributions) if creation.contributions else {}
        
        # Add collaborator if not already present
        if collaborator_id not in collaborators:
            collaborators.append(collaborator_id)
        
        # Record contribution
        if contribution_description:
            contributions[collaborator_id] = {
                "type": collaborator_type,
                "description": contribution_description,
                "contributed_at": datetime.now().isoformat()
            }
        
        # Update creation
        updates = {
            "collaborators": collaborators,
            "contributions": contributions
        }
        
        creation = await self.creation_repo.update(creation_id, updates)
        
        return {
            "creation_id": str(creation_id),
            "collaborator_id": collaborator_id,
            "collaborators": creation.collaborators,
            "message": f"{collaborator_id} added as collaborator"
        }
    
    async def evolve_creation(
        self,
        creation_id: UUID,
        evolution_description: str,
        evolution_type: str = "minor",  # 'minor', 'major', 'collaborative'
        evolved_by: Optional[str] = None,
        changes: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Evolve a creation to a new version"""
        creation = await self.creation_repo.get_by_id(creation_id)
        if not creation:
            raise ValueError("Creation not found")
        
        # Get current version and history
        current_version = creation.version if hasattr(creation, 'version') and creation.version else "1.0"
        evolution_history = list(creation.evolution_history) if hasattr(creation, 'evolution_history') and creation.evolution_history else []
        evolution_data = dict(creation.evolution_data) if hasattr(creation, 'evolution_data') and creation.evolution_data else {}
        
        # Calculate new version
        major, minor = map(int, current_version.split('.'))
        if evolution_type == "major":
            major += 1
            minor = 0
        else:
            minor += 1
        new_version = f"{major}.{minor}"
        
        # Record evolution in history
        evolution_entry = {
            "from_version": current_version,
            "to_version": new_version,
            "type": evolution_type,
            "description": evolution_description,
            "evolved_by": evolved_by,
            "changes": changes or {},
            "evolved_at": datetime.now().isoformat()
        }
        evolution_history.append(evolution_entry)
        
        # Update evolution data
        evolution_data.update({
            "current_version": new_version,
            "total_evolutions": len(evolution_history),
            "last_evolution": evolution_entry,
            "maturity": min(100, len(evolution_history) * 10),  # Maturity increases with evolutions
            "complexity": evolution_data.get("complexity", 1) + (0.1 if evolution_type == "minor" else 0.5)
        })
        
        # Update creation
        updates = {
            "version": new_version,
            "evolution_history": evolution_history,
            "evolution_data": evolution_data
        }
        
        # If description or content changed, update those too
        if changes:
            if "description" in changes:
                updates["description"] = changes["description"]
            if "content" in changes:
                updates["content"] = changes["content"]
        
        creation = await self.creation_repo.update(creation_id, updates)
        
        return {
            "creation_id": str(creation_id),
            "old_version": current_version,
            "new_version": new_version,
            "evolution_entry": evolution_entry,
            "evolution_data": evolution_data
        }
    
    async def get_evolution_history(
        self,
        creation_id: UUID
    ) -> Dict[str, Any]:
        """Get the evolution history of a creation"""
        creation = await self.creation_repo.get_by_id(creation_id)
        if not creation:
            raise ValueError("Creation not found")
        
        evolution_history = list(creation.evolution_history) if hasattr(creation, 'evolution_history') and creation.evolution_history else []
        evolution_data = dict(creation.evolution_data) if hasattr(creation, 'evolution_data') and creation.evolution_data else {}
        
        return {
            "creation_id": str(creation_id),
            "current_version": creation.version if hasattr(creation, 'version') else "1.0",
            "evolution_history": evolution_history,
            "evolution_data": evolution_data,
            "collaborators": list(creation.collaborators) if hasattr(creation, 'collaborators') and creation.collaborators else [],
            "contributions": dict(creation.contributions) if hasattr(creation, 'contributions') and creation.contributions else {}
        }
    
    async def collaborative_evolve(
        self,
        creation_id: UUID,
        collaborator_id: str,
        contribution: str,
        changes: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Evolve a creation through collaboration"""
        # Add collaborator if not already present
        await self.add_collaborator(
            creation_id=creation_id,
            collaborator_id=collaborator_id,
            contribution_description=contribution
        )
        
        # Evolve the creation
        evolution_result = await self.evolve_creation(
            creation_id=creation_id,
            evolution_description=f"Collaborative evolution by {collaborator_id}: {contribution}",
            evolution_type="collaborative",
            evolved_by=collaborator_id,
            changes=changes
        )
        
        return {
            **evolution_result,
            "collaborator": collaborator_id,
            "contribution": contribution
        }

