from sqlalchemy import Column, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class AttentionProgression(Base):
    __tablename__ = "attention_progressions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    base_points = Column(Integer, nullable=False, default=7)
    bonus_points = Column(Integer, nullable=False, default=0)
    total_points = Column(Integer, nullable=False, default=7)
    progression_level = Column(Integer, nullable=False, default=1)
    unlocked_achievements = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="attention_progression")

