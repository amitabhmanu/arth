from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_, func
from app.models.journal import JournalEntry, ReflectionPrompt
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime


class JournalRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_entry(
        self,
        session_id: uuid.UUID,
        entry_type: str,
        title: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> JournalEntry:
        """Create a new journal entry"""
        if metadata is None:
            metadata = {}
        if tags is None:
            tags = []
        
        entry = JournalEntry(
            id=uuid.uuid4(),
            session_id=session_id,
            entry_type=entry_type,
            title=title,
            content=content,
            entry_metadata=metadata,
            tags=tags,
            category=category
        )
        self.session.add(entry)
        await self.session.commit()
        await self.session.refresh(entry)
        return entry
    
    async def get_entry(self, entry_id: uuid.UUID) -> Optional[JournalEntry]:
        """Get a journal entry by ID"""
        result = await self.session.execute(
            select(JournalEntry).where(JournalEntry.id == entry_id)
        )
        return result.scalar_one_or_none()
    
    async def get_entries(
        self,
        session_id: uuid.UUID,
        entry_type: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        search_query: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[JournalEntry]:
        """Get journal entries with optional filters"""
        query = select(JournalEntry).where(
            JournalEntry.session_id == session_id
        )
        
        if entry_type:
            query = query.where(JournalEntry.entry_type == entry_type)
        
        if category:
            query = query.where(JournalEntry.category == category)
        
        if tags:
            # Search for entries that have any of the specified tags
            query = query.where(JournalEntry.tags.contains(tags))
        
        if search_query:
            # Search in title and content
            search_pattern = f"%{search_query}%"
            query = query.where(
                or_(
                    JournalEntry.title.ilike(search_pattern),
                    JournalEntry.content.ilike(search_pattern)
                )
            )
        
        query = query.order_by(desc(JournalEntry.created_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_entry(
        self,
        entry_id: uuid.UUID,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> Optional[JournalEntry]:
        """Update a journal entry"""
        entry = await self.get_entry(entry_id)
        if not entry:
            return None
        
        if title is not None:
            entry.title = title
        if content is not None:
            entry.content = content
        if tags is not None:
            entry.tags = tags
        if category is not None:
            entry.category = category
        
        await self.session.commit()
        await self.session.refresh(entry)
        return entry
    
    async def delete_entry(self, entry_id: uuid.UUID) -> bool:
        """Delete a journal entry"""
        entry = await self.get_entry(entry_id)
        if not entry:
            return False
        
        await self.session.delete(entry)
        await self.session.commit()
        return True
    
    async def count_entries(
        self,
        session_id: uuid.UUID,
        entry_type: Optional[str] = None,
        category: Optional[str] = None
    ) -> int:
        """Count journal entries for a session"""
        query = select(func.count(JournalEntry.id)).where(
            JournalEntry.session_id == session_id
        )
        
        if entry_type:
            query = query.where(JournalEntry.entry_type == entry_type)
        
        if category:
            query = query.where(JournalEntry.category == category)
        
        result = await self.session.execute(query)
        return result.scalar() or 0


class ReflectionPromptRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_prompt(
        self,
        session_id: uuid.UUID,
        prompt_text: str,
        journal_entry_id: Optional[uuid.UUID] = None
    ) -> ReflectionPrompt:
        """Create a new reflection prompt"""
        prompt = ReflectionPrompt(
            id=uuid.uuid4(),
            session_id=session_id,
            journal_entry_id=journal_entry_id,
            prompt_text=prompt_text,
            answered=False
        )
        self.session.add(prompt)
        await self.session.commit()
        await self.session.refresh(prompt)
        return prompt
    
    async def get_prompt(self, prompt_id: uuid.UUID) -> Optional[ReflectionPrompt]:
        """Get a reflection prompt by ID"""
        result = await self.session.execute(
            select(ReflectionPrompt).where(ReflectionPrompt.id == prompt_id)
        )
        return result.scalar_one_or_none()
    
    async def get_prompts(
        self,
        session_id: uuid.UUID,
        answered: Optional[bool] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[ReflectionPrompt]:
        """Get reflection prompts for a session"""
        query = select(ReflectionPrompt).where(
            ReflectionPrompt.session_id == session_id
        )
        
        if answered is not None:
            query = query.where(ReflectionPrompt.answered == answered)
        
        query = query.order_by(desc(ReflectionPrompt.created_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def answer_prompt(
        self,
        prompt_id: uuid.UUID,
        player_response: str
    ) -> Optional[ReflectionPrompt]:
        """Answer a reflection prompt"""
        prompt = await self.get_prompt(prompt_id)
        if not prompt:
            return None
        
        prompt.player_response = player_response
        prompt.answered = True
        prompt.answered_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(prompt)
        return prompt

