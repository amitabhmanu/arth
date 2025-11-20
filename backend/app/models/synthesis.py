from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class SynthesisCrisis(Base):
    __tablename__ = "synthesis_crises"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    crisis_id = Column(String(100), nullable=False, index=True)  # 'conflicting_duties', etc.
    crisis_type = Column(String(50), nullable=False)
    crisis_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    conflicting_philosophies = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    player_resolution = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=True)
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True, index=True)
    
    # Relationships
    session = relationship("GameSession", backref="synthesis_crises")

