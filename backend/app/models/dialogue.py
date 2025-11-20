from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.database.base import Base


class DialogueLog(Base):
    __tablename__ = "dialogue_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    mentor_id = Column(String(50), nullable=False)
    mentor_message = Column(Text, nullable=False)
    player_input = Column(Text, nullable=True)
    input_type = Column(String(20), nullable=False)  # 'guided', 'free_text', 'none'
    interaction_type = Column(String(50), nullable=True)  # 'ask_question', 'request_teaching', etc.
    choice_data = Column(JSON, nullable=True)
    llm_metadata = Column(JSON, nullable=True)
    sequence_number = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

