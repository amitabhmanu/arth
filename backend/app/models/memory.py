from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class Memory(Base):
    __tablename__ = "memories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    memory_type = Column(String(50), nullable=False, index=True)  # 'dialogue', 'location', 'event', 'reflection', 'achievement', 'creation'
    source_id = Column(String(200), nullable=True, index=True)  # ID of the source (mentor_id, location_id, event_id, etc.)
    source_type = Column(String(50), nullable=True)  # 'mentor', 'location', 'event', 'creation', etc.
    context = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Contextual data (region, time, relationships, etc.)
    memory_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Additional metadata
    significance_score = Column(String(20), nullable=False, default='normal')  # 'low', 'normal', 'high', 'profound'
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="memories")

