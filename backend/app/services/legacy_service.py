from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.legacy_repo import LegacyRepository
from app.database.repositories.creation_repo import CreationRepository
from uuid import UUID
from datetime import datetime


class LegacyService:
    def __init__(
        self,
        legacy_repo: LegacyRepository,
        creation_repo: Optional[CreationRepository] = None,
        llm_service: Optional[LLMService] = None
    ):
        self.legacy_repo = legacy_repo
        self.creation_repo = creation_repo
        self.llm_service = llm_service
    
    async def calculate_persistence(
        self,
        creation_id: Optional[UUID] = None,
        legacy_type: Optional[str] = None,
        impact_data: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Calculate persistence score (0.0 to 1.0) for a legacy item.
        Higher score = more likely to persist.
        """
        base_score = 0.5  # Base persistence
        
        # Factors that increase persistence:
        # - High impact on NPCs/world
        # - Deep relationships
        # - Community structures
        # - Completed creations
        
        if impact_data:
            # Impact on NPCs increases persistence
            npc_impact = impact_data.get("npc_count", 0)
            base_score += min(npc_impact * 0.1, 0.3)
            
            # Community structures persist more
            if legacy_type == "community_structure":
                base_score += 0.2
            
            # Completed creations persist more than abandoned
            if creation_id and self.creation_repo:
                creation = await self.creation_repo.get_by_id(creation_id)
                if creation and creation.released == "released":
                    base_score += 0.2
                elif creation and creation.released == "abandoned":
                    base_score -= 0.3
        
        # Normalize to 0.0-1.0
        return max(0.0, min(1.0, base_score))
    
    async def track_legacy(
        self,
        session_id: UUID,
        legacy_type: str,
        title: str,
        description: str,
        source_id: Optional[UUID] = None,
        source_type: Optional[str] = None,
        impact_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Track a new legacy item"""
        # Calculate initial persistence score
        persistence_score = await self.calculate_persistence(
            creation_id=source_id if source_type == "creation" else None,
            legacy_type=legacy_type,
            impact_data=impact_data or {}
        )
        
        # Create legacy item
        legacy = await self.legacy_repo.create(
            session_id=session_id,
            legacy_type=legacy_type,
            title=title,
            description=description,
            source_id=source_id,
            source_type=source_type,
            persistence_score=persistence_score,
            impact_data=impact_data or {}
        )
        
        return {
            "id": str(legacy.id),
            "legacy_type": legacy.legacy_type,
            "title": legacy.title,
            "description": legacy.description,
            "persistence_score": legacy.persistence_score,
            "created_at": legacy.created_at.isoformat() if legacy.created_at else None
        }
    
    async def get_legacy(
        self,
        session_id: UUID,
        legacy_type: Optional[str] = None,
        min_persistence: Optional[float] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get all legacy items for a session"""
        legacies = await self.legacy_repo.get_all_by_session(
            session_id=session_id,
            legacy_type=legacy_type,
            min_persistence=min_persistence,
            limit=limit,
            offset=offset
        )
        
        return {
            "legacy_items": [
                {
                    "id": str(l.id),
                    "legacy_type": l.legacy_type,
                    "title": l.title,
                    "description": l.description,
                    "persistence_score": l.persistence_score,
                    "mutation_history": l.mutation_history,
                    "impact_data": l.impact_data,
                    "created_at": l.created_at.isoformat() if l.created_at else None,
                    "last_updated": l.last_updated.isoformat() if l.last_updated else None
                }
                for l in legacies
            ],
            "total": len(legacies)
        }
    
    async def calculate_mutation(
        self,
        legacy_id: UUID,
        time_passed_days: int = 30
    ) -> Dict[str, Any]:
        """
        Calculate how a legacy item has mutated over time.
        Uses LLM to generate mutation narrative if available.
        """
        legacy = await self.legacy_repo.get_by_id(legacy_id)
        if not legacy:
            raise ValueError("Legacy item not found")
        
        # Generate mutation using LLM if available
        mutation_description = None
        if self.llm_service:
            try:
                mutation_description = await self.llm_service.simulate_mutation(
                    legacy_item={
                        "title": legacy.title,
                        "description": legacy.description,
                        "legacy_type": legacy.legacy_type,
                        "impact_data": legacy.impact_data
                    },
                    time_passed=time_passed_days
                )
            except Exception as e:
                # Fallback if LLM fails
                mutation_description = f"The legacy has evolved over {time_passed_days} days."
        
        # Create mutation entry
        mutation_data = {
            "time_passed_days": time_passed_days,
            "description": mutation_description or "Legacy has evolved",
            "previous_persistence": legacy.persistence_score
        }
        
        # Add mutation to history
        await self.legacy_repo.add_mutation(legacy_id, mutation_data)
        
        # Recalculate persistence (may change over time)
        new_persistence = await self.calculate_persistence(
            legacy_type=legacy.legacy_type,
            impact_data=legacy.impact_data
        )
        await self.legacy_repo.update_persistence_score(legacy_id, new_persistence)
        
        return {
            "mutation": mutation_data,
            "new_persistence_score": new_persistence
        }
    
    async def measure_impact(
        self,
        legacy_id: UUID
    ) -> Dict[str, Any]:
        """Measure the impact of a legacy item on the world/NPCs"""
        legacy = await self.legacy_repo.get_by_id(legacy_id)
        if not legacy:
            raise ValueError("Legacy item not found")
        
        impact_data = legacy.impact_data or {}
        
        return {
            "legacy_id": str(legacy_id),
            "impact_data": impact_data,
            "persistence_score": legacy.persistence_score,
            "mutations_count": len(legacy.mutation_history) if legacy.mutation_history else 0
        }
    
    async def recalculate_all_persistence(
        self,
        session_id: UUID
    ) -> Dict[str, Any]:
        """Recalculate persistence scores for all legacy items in a session"""
        legacies = await self.legacy_repo.get_all_by_session(session_id)
        
        updated_count = 0
        for legacy in legacies:
            new_score = await self.calculate_persistence(
                creation_id=legacy.source_id if legacy.source_type == "creation" else None,
                legacy_type=legacy.legacy_type,
                impact_data=legacy.impact_data or {}
            )
            await self.legacy_repo.update_persistence_score(legacy.id, new_score)
            updated_count += 1
        
        return {
            "updated_count": updated_count,
            "message": f"Recalculated persistence for {updated_count} legacy items"
        }

