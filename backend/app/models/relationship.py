from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
from app.database.base import Base


class Relationship(Base):
    __tablename__ = "relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    mentor_id = Column(String(50), nullable=False, index=True)
    understanding_level = Column(Integer, nullable=False, default=0)
    trust_level = Column(Integer, nullable=False, default=0)
    impact_level = Column(Integer, nullable=False, default=0)
    relationship_level = Column(Integer, nullable=False, default=1)
    # Use JSONB for PostgreSQL, JSON for SQLite (fallback)
    progression_history = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=True, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        UniqueConstraint('session_id', 'mentor_id', name='uq_relationships_session_mentor'),
        CheckConstraint('understanding_level >= 0 AND understanding_level <= 100', name='ck_relationships_understanding'),
        CheckConstraint('trust_level >= 0 AND trust_level <= 100', name='ck_relationships_trust'),
        CheckConstraint('impact_level >= 0 AND impact_level <= 100', name='ck_relationships_impact'),
        CheckConstraint('relationship_level >= 1 AND relationship_level <= 4', name='ck_relationships_level'),
    )

