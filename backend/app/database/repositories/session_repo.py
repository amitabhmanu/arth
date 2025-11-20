from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.session import GameSession
from typing import Optional, List
import uuid
from datetime import datetime


class SessionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(
        self,
        user_id: uuid.UUID,
        session_name: str = "ARTH",
        game_state: dict = None,
        game_mode: str = "normal",
        challenge_mode: Optional[str] = None,
        source_session_id: Optional[uuid.UUID] = None,
        selected_path: Optional[str] = None,
        ng_plus_bonuses: Optional[dict] = None
    ) -> GameSession:
        """Create a new game session"""
        if game_state is None:
            game_state = {
                "currentMentor": None,
                "dialogueState": {
                    "currentSequence": 0,
                    "lastMentorMessage": None,
                    "lastPlayerInput": None
                },
                "choices": [],
                "relationships": {},
                "philosophicalProfile": {},
                "worldState": {}
            }
        
        session = GameSession(
            id=uuid.uuid4(),
            user_id=user_id,
            session_name=session_name,
            game_state=game_state,
            game_mode=game_mode,
            challenge_mode=challenge_mode,
            source_session_id=source_session_id,
            selected_path=selected_path,
            ng_plus_bonuses=ng_plus_bonuses or {}
        )
        self.session.add(session)
        await self.session.commit()
        await self.session.refresh(session)
        return session
    
    async def get_by_id(self, session_id: uuid.UUID) -> Optional[GameSession]:
        """Get session by ID"""
        result = await self.session.execute(
            select(GameSession).where(GameSession.id == session_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_user_id(self, user_id: uuid.UUID) -> List[GameSession]:
        """Get all sessions for a user"""
        result = await self.session.execute(
            select(GameSession)
            .where(GameSession.user_id == user_id)
            .order_by(desc(GameSession.last_played_at))
        )
        return list(result.scalars().all())
    
    async def update(
        self,
        session_id: uuid.UUID,
        updates: dict
    ) -> Optional[GameSession]:
        """Update session"""
        session = await self.get_by_id(session_id)
        if not session:
            return None
        
        for key, value in updates.items():
            if hasattr(session, key):
                setattr(session, key, value)
        
        session.last_played_at = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(session)
        return session
    
    async def delete(self, session_id: uuid.UUID) -> bool:
        """Delete session"""
        session = await self.get_by_id(session_id)
        if not session:
            return False
        
        await self.session.delete(session)
        await self.session.commit()
        return True

