from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.session_repo import SessionRepository
from app.models.user import User
from typing import List, Optional
from uuid import UUID
from app.services.background_tasks import trigger_music_generation


class SessionService:
    def __init__(self, session: AsyncSession):
        self.session_repo = SessionRepository(session)
    
    async def create_session(
        self,
        user: User,
        session_name: str = "ARTH",
        game_mode: str = "normal",
        challenge_mode: Optional[str] = None,
        selected_path: Optional[str] = None
    ) -> dict:
        """Create a new game session"""
        game_session = await self.session_repo.create(
            user_id=user.id,
            session_name=session_name,
            game_mode=game_mode,
            challenge_mode=challenge_mode,
            selected_path=selected_path
        )
        
        session_id = str(game_session.id)
        
        # Trigger background music generation (non-blocking)
        trigger_music_generation(session_id)
        
        return {
            "id": session_id,
            "session_name": game_session.session_name,
            "game_state": game_session.game_state,
            "current_mentor_id": game_session.current_mentor_id,
            "created_at": game_session.created_at.isoformat(),
            "updated_at": game_session.updated_at.isoformat() if game_session.updated_at else None,
            "last_played_at": game_session.last_played_at.isoformat()
        }
    
    async def get_session(self, session_id: str, user: User) -> Optional[dict]:
        """Get a session by ID (must belong to user)"""
        session = await self.session_repo.get_by_id(UUID(session_id))
        
        if not session:
            return None
        
        if session.user_id != user.id:
            return None
        
        return {
            "id": str(session.id),
            "session_name": session.session_name,
            "game_state": session.game_state,
            "current_mentor_id": session.current_mentor_id,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
            "last_played_at": session.last_played_at.isoformat()
        }
    
    async def list_sessions(self, user: User) -> List[dict]:
        """List all sessions for a user"""
        sessions = await self.session_repo.get_by_user_id(user.id)
        
        return [
            {
                "id": str(session.id),
                "session_name": session.session_name,
                "current_mentor_id": session.current_mentor_id,
                "created_at": session.created_at.isoformat(),
                "last_played_at": session.last_played_at.isoformat()
            }
            for session in sessions
        ]
    
    async def update_session(
        self,
        session_id: str,
        user: User,
        updates: dict
    ) -> Optional[dict]:
        """Update a session (must belong to user)"""
        session = await self.session_repo.get_by_id(UUID(session_id))
        
        if not session:
            return None
        
        if session.user_id != user.id:
            return None
        
        updated = await self.session_repo.update(UUID(session_id), updates)
        
        if not updated:
            return None
        
        return {
            "id": str(updated.id),
            "session_name": updated.session_name,
            "game_state": updated.game_state,
            "current_mentor_id": updated.current_mentor_id,
            "created_at": updated.created_at.isoformat(),
            "updated_at": updated.updated_at.isoformat() if updated.updated_at else None,
            "last_played_at": updated.last_played_at.isoformat()
        }
    
    async def delete_session(self, session_id: str, user: User) -> bool:
        """Delete a session (must belong to user)"""
        session = await self.session_repo.get_by_id(UUID(session_id))
        
        if not session:
            return False
        
        if session.user_id != user.id:
            return False
        
        return await self.session_repo.delete(UUID(session_id))

