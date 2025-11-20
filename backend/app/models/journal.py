from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class JournalEntry(Base):
    __tablename__ = "journal_entries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    entry_type = Column(String(50), nullable=False)  # 'auto', 'player', 'reflection', 'synthesis'
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    entry_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    tags = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    category = Column(String(50), nullable=True)  # 'dialogue', 'choice', 'reflection', 'insight', 'synthesis'
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="journal_entries")
    reflection_prompts = relationship("ReflectionPrompt", back_populates="journal_entry", cascade="all, delete-orphan")


class ReflectionPrompt(Base):
    __tablename__ = "reflection_prompts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    journal_entry_id = Column(UUID(as_uuid=True), ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt_text = Column(Text, nullable=False)
    player_response = Column(Text, nullable=True)
    answered = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    answered_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    journal_entry = relationship("JournalEntry", back_populates="reflection_prompts")
    session = relationship("GameSession", backref="reflection_prompts")

