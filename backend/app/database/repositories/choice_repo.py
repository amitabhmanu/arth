from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.choice import ChoiceLog
from typing import List, Optional
import uuid


class ChoiceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        session_id: uuid.UUID,
        choice_id: str,
        choice_text: str,
        choice_type: str,
        context: str,
        impact_data: Optional[dict] = None
    ) -> ChoiceLog:
        """Create a new choice log entry"""
        if impact_data is None:
            impact_data = {}
        
        choice_log = ChoiceLog(
            id=uuid.uuid4(),
            session_id=session_id,
            choice_id=choice_id,
            choice_text=choice_text,
            choice_type=choice_type,
            context=context,
            impact_data=impact_data
        )
        self.session.add(choice_log)
        await self.session.commit()
        await self.session.refresh(choice_log)
        return choice_log
    
    async def get_by_session(
        self,
        session_id: uuid.UUID,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[ChoiceLog]:
        """Get choice logs for a session"""
        query = select(ChoiceLog).where(
            ChoiceLog.session_id == session_id
        ).order_by(desc(ChoiceLog.created_at))
        
        if limit:
            query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

