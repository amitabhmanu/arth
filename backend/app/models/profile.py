from sqlalchemy import Column, DateTime, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
from app.database.base import Base


class PhilosophicalProfile(Base):
    __tablename__ = "philosophical_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    # Use JSONB for PostgreSQL, JSON for SQLite (fallback)
    alignment_scores = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    choice_patterns = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    dominant_traditions = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

