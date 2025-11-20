from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
from uuid import UUID
from datetime import datetime


class JournalService:
    def __init__(
        self,
        journal_repo: JournalRepository,
        reflection_prompt_repo: ReflectionPromptRepository,
        llm_service: LLMService
    ):
        self.journal_repo = journal_repo
        self.reflection_prompt_repo = reflection_prompt_repo
        self.llm_service = llm_service
    
    async def create_entry(
        self,
        session_id: UUID,
        entry_type: str,
        title: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a player-written journal entry"""
        entry = await self.journal_repo.create_entry(
            session_id=session_id,
            entry_type=entry_type,
            title=title,
            content=content,
            metadata=metadata or {},
            tags=tags or [],
            category=category
        )
        
        return {
            "id": str(entry.id),
            "entry_type": entry.entry_type,
            "title": entry.title,
            "content": entry.content,
            "metadata": entry.entry_metadata,
            "tags": entry.tags,
            "category": entry.category,
            "created_at": entry.created_at.isoformat() if entry.created_at else None
        }
    
    async def generate_auto_entry(
        self,
        session_id: UUID,
        trigger: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate an auto journal entry using LLM"""
        # Get journal entry from LLM
        llm_response = await self.llm_service.generate_journal_entry(
            trigger=trigger,
            context=context
        )
        
        # Create entry
        entry = await self.journal_repo.create_entry(
            session_id=session_id,
            entry_type="auto",
            title=llm_response.get("title", "Journal Entry"),
            content=llm_response.get("content", ""),
            metadata=context,
            tags=llm_response.get("tags", []),
            category=self._determine_category(trigger)
        )
        
        return {
            "id": str(entry.id),
            "entry_type": entry.entry_type,
            "title": entry.title,
            "content": entry.content,
            "metadata": entry.entry_metadata,
            "tags": entry.tags,
            "category": entry.category,
            "created_at": entry.created_at.isoformat() if entry.created_at else None
        }
    
    async def get_entries(
        self,
        session_id: UUID,
        entry_type: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        search_query: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get journal entries with filters"""
        entries = await self.journal_repo.get_entries(
            session_id=session_id,
            entry_type=entry_type,
            category=category,
            tags=tags,
            search_query=search_query,
            limit=limit,
            offset=offset
        )
        
        total = await self.journal_repo.count_entries(
            session_id=session_id,
            entry_type=entry_type,
            category=category
        )
        
        return {
            "entries": [
                {
                    "id": str(entry.id),
                    "entry_type": entry.entry_type,
                    "title": entry.title,
                    "content": entry.content,
                    "metadata": entry.entry_metadata,
                    "tags": entry.tags,
                    "category": entry.category,
                    "created_at": entry.created_at.isoformat() if entry.created_at else None
                }
                for entry in entries
            ],
            "total": total,
            "limit": limit,
            "offset": offset
        }
    
    async def get_entry(self, session_id: UUID, entry_id: UUID) -> Optional[Dict[str, Any]]:
        """Get a single journal entry"""
        entry = await self.journal_repo.get_entry(entry_id)
        if not entry or entry.session_id != session_id:
            return None
        
        return {
            "id": str(entry.id),
            "entry_type": entry.entry_type,
            "title": entry.title,
            "content": entry.content,
            "metadata": entry.entry_metadata,
            "tags": entry.tags,
            "category": entry.category,
            "created_at": entry.created_at.isoformat() if entry.created_at else None,
            "updated_at": entry.updated_at.isoformat() if entry.updated_at else None
        }
    
    async def update_entry(
        self,
        session_id: UUID,
        entry_id: UUID,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Update a journal entry"""
        entry = await self.journal_repo.get_entry(entry_id)
        if not entry or entry.session_id != session_id:
            return None
        
        updated_entry = await self.journal_repo.update_entry(
            entry_id=entry_id,
            title=title,
            content=content,
            tags=tags,
            category=category
        )
        
        if not updated_entry:
            return None
        
        return {
            "id": str(updated_entry.id),
            "entry_type": updated_entry.entry_type,
            "title": updated_entry.title,
            "content": updated_entry.content,
            "metadata": updated_entry.entry_metadata,
            "tags": updated_entry.tags,
            "category": updated_entry.category,
            "created_at": updated_entry.created_at.isoformat() if updated_entry.created_at else None,
            "updated_at": updated_entry.updated_at.isoformat() if updated_entry.updated_at else None
        }
    
    async def delete_entry(self, session_id: UUID, entry_id: UUID) -> bool:
        """Delete a journal entry"""
        entry = await self.journal_repo.get_entry(entry_id)
        if not entry or entry.session_id != session_id:
            return False
        
        return await self.journal_repo.delete_entry(entry_id)
    
    async def create_reflection_prompt(
        self,
        session_id: UUID,
        prompt_text: str,
        journal_entry_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """Create a reflection prompt"""
        prompt = await self.reflection_prompt_repo.create_prompt(
            session_id=session_id,
            prompt_text=prompt_text,
            journal_entry_id=journal_entry_id
        )
        
        return {
            "id": str(prompt.id),
            "journal_entry_id": str(prompt.journal_entry_id) if prompt.journal_entry_id else None,
            "prompt_text": prompt.prompt_text,
            "answered": prompt.answered,
            "created_at": prompt.created_at.isoformat() if prompt.created_at else None
        }
    
    async def get_reflection_prompts(
        self,
        session_id: UUID,
        answered: Optional[bool] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get reflection prompts for a session"""
        prompts = await self.reflection_prompt_repo.get_prompts(
            session_id=session_id,
            answered=answered,
            limit=limit,
            offset=offset
        )
        
        return {
            "prompts": [
                {
                    "id": str(prompt.id),
                    "journal_entry_id": str(prompt.journal_entry_id) if prompt.journal_entry_id else None,
                    "prompt_text": prompt.prompt_text,
                    "player_response": prompt.player_response,
                    "answered": prompt.answered,
                    "created_at": prompt.created_at.isoformat() if prompt.created_at else None,
                    "answered_at": prompt.answered_at.isoformat() if prompt.answered_at else None
                }
                for prompt in prompts
            ]
        }
    
    async def answer_reflection_prompt(
        self,
        session_id: UUID,
        prompt_id: UUID,
        player_response: str
    ) -> Optional[Dict[str, Any]]:
        """Answer a reflection prompt"""
        prompt = await self.reflection_prompt_repo.get_prompt(prompt_id)
        if not prompt or prompt.session_id != session_id:
            return None
        
        answered_prompt = await self.reflection_prompt_repo.answer_prompt(
            prompt_id=prompt_id,
            player_response=player_response
        )
        
        if not answered_prompt:
            return None
        
        return {
            "id": str(answered_prompt.id),
            "journal_entry_id": str(answered_prompt.journal_entry_id) if answered_prompt.journal_entry_id else None,
            "prompt_text": answered_prompt.prompt_text,
            "player_response": answered_prompt.player_response,
            "answered": answered_prompt.answered,
            "created_at": answered_prompt.created_at.isoformat() if answered_prompt.created_at else None,
            "answered_at": answered_prompt.answered_at.isoformat() if answered_prompt.answered_at else None
        }
    
    def _determine_category(self, trigger: str) -> str:
        """Determine journal entry category from trigger"""
        if trigger.startswith("location_visit:"):
            return "exploration"
        elif "dialogue" in trigger.lower():
            return "dialogue"
        elif "choice" in trigger.lower():
            return "choice"
        elif "reflection" in trigger.lower():
            return "reflection"
        elif "synthesis" in trigger.lower():
            return "synthesis"
        elif "paradox" in trigger.lower() or "investigation" in trigger.lower():
            return "philosophical_investigation"
        else:
            return "general"

