from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class GameSession(Base):
    __tablename__ = "game_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_name = Column(String(100), nullable=False, default="ARTH")
    game_state = Column(JSON, nullable=False, default={})
    current_mentor_id = Column(String(50), nullable=True)
    current_region_id = Column(String(50), nullable=True)
    game_mode = Column(String(50), nullable=False, default="normal")  # 'normal', 'new_game_plus', 'challenge'
    challenge_mode = Column(String(50), nullable=True)  # 'hardcore', 'minimalist', 'explorer', 'philosopher', etc.
    source_session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="SET NULL"), nullable=True)  # For New Game+
    selected_path = Column(String(50), nullable=True)  # Starting philosophical path/approach
    ng_plus_bonuses = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default={})  # Bonuses from previous playthrough
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_played_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", backref="sessions")

