from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class PatternAnalysis(Base):
    __tablename__ = "pattern_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    pattern_type = Column(String(50), nullable=False, index=True)  # 'choice', 'philosophical', 'relationship', 'temporal'
    pattern_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    visualization_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="pattern_analyses")
    
    __table_args__ = (
        UniqueConstraint('session_id', 'pattern_type', name='uq_pattern_analyses_session_pattern'),
    )

