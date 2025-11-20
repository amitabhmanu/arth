from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.dialogue import DialogueLog
from typing import List, Optional
import uuid


class DialogueRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save_message(
        self,
        session_id: uuid.UUID,
        mentor_id: str,
        mentor_message: str,
        player_input: Optional[str] = None,
        input_type: str = "none",
        interaction_type: Optional[str] = None,
        choice_data: Optional[dict] = None,
        sequence_number: int = 1,
        llm_metadata: Optional[dict] = None
    ) -> DialogueLog:
        """Save a dialogue message"""
        dialogue_log = DialogueLog(
            id=uuid.uuid4(),
            session_id=session_id,
            mentor_id=mentor_id,
            mentor_message=mentor_message,
            player_input=player_input,
            input_type=input_type,
            interaction_type=interaction_type,
            choice_data=choice_data,
            sequence_number=sequence_number,
            llm_metadata=llm_metadata
        )
        self.session.add(dialogue_log)
        await self.session.commit()
        await self.session.refresh(dialogue_log)
        return dialogue_log
    
    async def get_history(
        self,
        session_id: uuid.UUID,
        mentor_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[DialogueLog]:
        """Get dialogue history for a session"""
        query = select(DialogueLog).where(
            DialogueLog.session_id == session_id
        )
        
        if mentor_id:
            query = query.where(DialogueLog.mentor_id == mentor_id)
        
        query = query.order_by(DialogueLog.sequence_number).limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_latest_sequence(
        self,
        session_id: uuid.UUID,
        mentor_id: str
    ) -> int:
        """Get the latest sequence number for a session and mentor"""
        result = await self.session.execute(
            select(DialogueLog.sequence_number)
            .where(
                (DialogueLog.session_id == session_id) &
                (DialogueLog.mentor_id == mentor_id)
            )
            .order_by(desc(DialogueLog.sequence_number))
            .limit(1)
        )
        latest = result.scalar_one_or_none()
        return latest if latest else 0
    
    async def get_recent(
        self,
        session_id: uuid.UUID,
        mentor_id: str,
        limit: int = 3
    ) -> List[DialogueLog]:
        """Get recent dialogue entries for a session and mentor (for cross-mentor references)"""
        result = await self.session.execute(
            select(DialogueLog)
            .where(
                (DialogueLog.session_id == session_id) &
                (DialogueLog.mentor_id == mentor_id)
            )
            .order_by(desc(DialogueLog.sequence_number))
            .limit(limit)
        )
        return list(result.scalars().all())

