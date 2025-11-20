from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.investigation_repo import InvestigationRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from app.database.repositories.investigation_discovery_repo import InvestigationDiscoveryRepository
from typing import Optional, List, Dict, Any
from uuid import UUID
import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.services.journal_service import JournalService

logger = logging.getLogger(__name__)


class InvestigationService:
    def __init__(
        self,
        session: AsyncSession,
        relationship_repo: RelationshipRepository,
        journal_service: Optional['JournalService'] = None
    ):
        self.investigation_repo = InvestigationRepository(session)
        self.discovery_repo = InvestigationDiscoveryRepository(session)
        self.relationship_repo = relationship_repo
        self.journal_service = journal_service
        self._investigations_cache = {}
        self._load_investigations()
    
    def _load_investigations(self):
        """Load investigation definitions from JSON files"""
        investigations_dir = Path(__file__).parent.parent.parent / "data" / "philosophical_investigations"
        
        if not investigations_dir.exists():
            logger.warning(f"Investigations directory not found: {investigations_dir}")
            return
        
        for investigation_file in investigations_dir.glob("*.json"):
            try:
                with open(investigation_file, 'r', encoding='utf-8') as f:
                    investigation_data = json.load(f)
                    investigation_id = investigation_data.get("investigation_id")
                    if investigation_id:
                        self._investigations_cache[investigation_id] = investigation_data
            except Exception as e:
                logger.error(f"Error loading investigation file {investigation_file}: {e}")
    
    def get_investigation_definition(self, investigation_id: str) -> Optional[Dict[str, Any]]:
        """Get investigation definition by ID"""
        return self._investigations_cache.get(investigation_id)
    
    def get_all_investigation_definitions(self) -> Dict[str, Dict[str, Any]]:
        """Get all investigation definitions"""
        return self._investigations_cache.copy()
    
    async def check_discovery_triggers(
        self,
        session_id: UUID,
        region: Optional[str] = None,
        observations: Optional[List[str]] = None,
        relationship_levels: Optional[Dict[str, int]] = None,
        location_id: Optional[str] = None,
        visit_count: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Check if any investigations can be discovered based on current context"""
        discoverable = []
        
        # Get player's discovered investigations
        discovered = await self.investigation_repo.get_investigations(session_id, completed=False)
        discovered_ids = {inv.investigation_id for inv in discovered}
        
        # Check each investigation definition
        for investigation_id, investigation_def in self._investigations_cache.items():
            # Skip if already discovered
            if investigation_id in discovered_ids:
                continue
            
            trigger = investigation_def.get("discovery_trigger", {})
            
            # Check region match
            if region and trigger.get("region"):
                if region != trigger.get("region"):
                    continue
            
            # Check location ID match
            if location_id and trigger.get("location_id"):
                if location_id != trigger.get("location_id"):
                    continue
            
            # Check visit count requirement
            if visit_count is not None and trigger.get("min_visit_count"):
                min_visits = trigger.get("min_visit_count")
                if visit_count < min_visits:
                    continue
            
            # Check observation keywords
            if observations and trigger.get("observation_keywords"):
                keywords = trigger.get("observation_keywords", [])
                if not any(keyword.lower() in " ".join(observations).lower() for keyword in keywords):
                    continue
            
            # Check relationship level
            if relationship_levels and trigger.get("relationship_level"):
                req_level = trigger.get("relationship_level", ">= 1")
                # Parse requirement (e.g., ">= 1" or ">= 2")
                if req_level.startswith(">="):
                    min_level = int(req_level.replace(">=", "").strip())
                    if not any(level >= min_level for level in relationship_levels.values()):
                        continue
                elif req_level.startswith(">"):
                    min_level = int(req_level.replace(">", "").strip())
                    if not any(level > min_level for level in relationship_levels.values()):
                        continue
            
            # Check prerequisites
            prerequisites = trigger.get("prerequisite_investigations", [])
            if prerequisites:
                prerequisite_ids = {inv.investigation_id for inv in discovered if inv.completed_at is not None}
                if not all(prereq in prerequisite_ids for prereq in prerequisites):
                    continue
            
            # All checks passed
            discoverable.append({
                "investigation_id": investigation_id,
                "title": investigation_def.get("title", investigation_id),
                "category": investigation_def.get("category", "unknown"),
                "challenge_type": investigation_def.get("challenge_type", "unknown"),
                "description": investigation_def.get("description", "")
            })
        
        return discoverable
    
    async def discover_investigation(
        self,
        session_id: UUID,
        investigation_id: str,
        discovery_context: Optional[Dict[str, Any]] = None,
        hint_ids: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """Mark an investigation as discovered"""
        # Check if already discovered
        existing = await self.investigation_repo.get_investigation_by_session_and_id(
            session_id,
            investigation_id
        )
        
        if existing:
            return await self._format_investigation_response(existing)
        
        # Get investigation definition
        investigation_def = self.get_investigation_definition(investigation_id)
        if not investigation_def:
            return None
        
        # Get hints that led to discovery
        hints_received = []
        if hint_ids:
            hints_received = hint_ids
        else:
            # Get all hint records for this investigation
            hint_records = await self.discovery_repo.get_hints_received(session_id, investigation_id)
            hints_received = [str(h.id) for h in hint_records]
        
        # Create investigation with discovery context
        investigation = await self.investigation_repo.create_investigation(
            session_id=session_id,
            investigation_id=investigation_id,
            current_stage=1,
            investigation_metadata={
                "title": investigation_def.get("title"),
                "category": investigation_def.get("category"),
                "challenge_type": investigation_def.get("challenge_type"),
                "discovery_context": discovery_context or {},
                "discovery_hints_received": hints_received
            }
        )
        
        # Update discovery context in investigation (merge with existing metadata)
        existing_metadata = investigation.investigation_metadata or {}
        updated_metadata = {
            **existing_metadata,
            "discovery_context": discovery_context or {},
            "discovery_hints_received": hints_received
        }
        
        await self.investigation_repo.update_investigation(
            investigation.id,
            investigation_metadata=updated_metadata
        )
        
        # Refresh investigation to get updated metadata
        investigation = await self.investigation_repo.get_investigation(investigation.id)
        
        # Mark any pending discovery records as successful
        discovery_records = await self.discovery_repo.get_by_investigation(session_id, investigation_id)
        for record in discovery_records:
            if record.was_successful is None:
                await self.discovery_repo.mark_successful(record.id)
        
        # Generate journal entry for discovery if journal service is available
        if self.journal_service:
            try:
                stage_data = investigation_def.get("stages", [{}])[0] if investigation_def.get("stages") else {}
                await self.journal_service.generate_auto_entry(
                    session_id=session_id,
                    trigger="paradox_encounter",
                    context={
                        "investigation_id": investigation_id,
                        "investigation_title": investigation_def.get("title"),
                        "investigation_category": investigation_def.get("category"),
                        "challenge_type": investigation_def.get("challenge_type"),
                        "investigation_description": investigation_def.get("description"),
                        "stage": 1,
                        "situation": stage_data.get("situation", ""),
                        "discovered_at": investigation.discovered_at.isoformat() if investigation.discovered_at else None
                    }
                )
            except Exception as e:
                logger.error(f"Error generating journal entry for investigation discovery: {e}")
        
        return await self._format_investigation_response(investigation)
    
    async def get_investigation(
        self,
        session_id: UUID,
        investigation_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get investigation details"""
        investigation = await self.investigation_repo.get_investigation_by_session_and_id(
            session_id,
            investigation_id
        )
        
        if not investigation:
            return None
        
        return await self._format_investigation_response(investigation)
    
    async def progress_investigation(
        self,
        session_id: UUID,
        investigation_id: str,
        stage: int,
        player_response: Optional[str] = None,
        mentor_perspectives_viewed: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """Advance investigation to next stage"""
        investigation = await self.investigation_repo.get_investigation_by_session_and_id(
            session_id,
            investigation_id
        )
        
        if not investigation:
            return None
        
        investigation_def = self.get_investigation_definition(investigation_id)
        if not investigation_def:
            return None
        
        stages = investigation_def.get("stages", [])
        current_stage_data = next((s for s in stages if s.get("stage") == stage), None)
        
        if not current_stage_data:
            return None
        
        # Create or update progress for this stage
        progress_records = await self.investigation_repo.get_progress(
            investigation.id,
            stage_number=stage
        )
        
        if progress_records:
            progress = progress_records[0]
            # Update existing progress
            player_responses = list(progress.player_responses) if progress.player_responses else []
            if player_response:
                player_responses.append(player_response)
            
            mentor_viewed = list(progress.mentor_perspectives_viewed) if progress.mentor_perspectives_viewed else []
            if mentor_perspectives_viewed:
                mentor_viewed.extend([m for m in mentor_perspectives_viewed if m not in mentor_viewed])
            
            await self.investigation_repo.update_progress(
                progress.id,
                player_responses=player_responses,
                mentor_perspectives_viewed=mentor_viewed
            )
        else:
            # Create new progress
            player_responses = [player_response] if player_response else []
            await self.investigation_repo.create_progress(
                investigation.id,
                stage_number=stage,
                player_responses=player_responses,
                mentor_perspectives_viewed=mentor_perspectives_viewed or []
            )
        
        # Check if this stage completes the investigation
        if current_stage_data.get("completes_investigation"):
            await self.investigation_repo.update_investigation(
                investigation.id,
                current_stage=stage,
                completed=True
            )
        else:
            # Move to next stage
            next_stage = stage + 1
            await self.investigation_repo.update_investigation(
                investigation.id,
                current_stage=next_stage
            )
        
        # Refresh investigation
        investigation = await self.investigation_repo.get_investigation_by_session_and_id(
            session_id,
            investigation_id
        )
        
        return await self._format_investigation_response(investigation)
    
    async def get_available_investigations(
        self,
        session_id: UUID,
        region: Optional[str] = None,
        observations: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Get list of investigations available for discovery"""
        # Get relationship levels
        relationships = await self.relationship_repo.get_all(session_id)
        relationship_levels = {rel.mentor_id: rel.relationship_level for rel in relationships}
        
        return await self.check_discovery_triggers(
            session_id,
            region=region,
            observations=observations,
            relationship_levels=relationship_levels
        )
    
    async def get_discovered_investigations(
        self,
        session_id: UUID,
        completed: Optional[bool] = None
    ) -> List[Dict[str, Any]]:
        """Get list of player's discovered investigations"""
        investigations = await self.investigation_repo.get_investigations(
            session_id,
            completed=completed
        )
        
        return [await self._format_investigation_response(inv) for inv in investigations]
    
    async def get_mentor_perspectives(
        self,
        investigation_id: str,
        stage: int,
        mentor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get mentor perspectives on an investigation stage"""
        investigation_def = self.get_investigation_definition(investigation_id)
        if not investigation_def:
            return {}
        
        stages = investigation_def.get("stages", [])
        stage_data = next((s for s in stages if s.get("stage") == stage), None)
        
        if not stage_data:
            return {}
        
        perspectives = stage_data.get("mentor_perspectives", {})
        
        if mentor_id:
            return {mentor_id: perspectives.get(mentor_id)}
        
        return perspectives
    
    async def _format_investigation_response(
        self,
        investigation
    ) -> Dict[str, Any]:
        """Format investigation for API response"""
        investigation_def = self.get_investigation_definition(investigation.investigation_id)
        
        if not investigation_def:
            return {
                "id": str(investigation.id),
                "investigation_id": investigation.investigation_id,
                "current_stage": investigation.current_stage,
                "discovered_at": investigation.discovered_at.isoformat() if investigation.discovered_at else None,
                "completed_at": investigation.completed_at.isoformat() if investigation.completed_at else None,
                "player_insights": investigation.player_insights or {}
            }
        
        stages = investigation_def.get("stages", [])
        current_stage_data = next(
            (s for s in stages if s.get("stage") == investigation.current_stage),
            None
        )
        
        return {
            "id": str(investigation.id),
            "investigation_id": investigation.investigation_id,
            "title": investigation_def.get("title", investigation.investigation_id),
            "category": investigation_def.get("category", "unknown"),
            "challenge_type": investigation_def.get("challenge_type", "unknown"),
            "description": investigation_def.get("description", ""),
            "current_stage": investigation.current_stage,
            "current_stage_data": current_stage_data,
            "discovered_at": investigation.discovered_at.isoformat() if investigation.discovered_at else None,
            "completed_at": investigation.completed_at.isoformat() if investigation.completed_at else None,
            "player_insights": investigation.player_insights or {},
            "total_stages": len(stages)
        }

