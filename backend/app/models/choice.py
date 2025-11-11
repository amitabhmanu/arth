from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
from app.database.base import Base


class ChoiceLog(Base):
    __tablename__ = "choice_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    choice_id = Column(String(100), nullable=False)
    choice_text = Column(Text, nullable=False)
    choice_type = Column(String(20), nullable=False)  # 'guided', 'free_text'
    context = Column(String(100), nullable=False)  # 'dialogue_with_marcus', 'cross_mentor_choice', etc.
    # Use JSONB for PostgreSQL, JSON for SQLite (fallback)
    impact_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=True, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

