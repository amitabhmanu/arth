from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class InvestigationDiscovery(Base):
    """Track discovery attempts and hints for investigations"""
    __tablename__ = "investigation_discoveries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    investigation_id = Column(String(100), nullable=False, index=True)  # Investigation being discovered
    discovery_type = Column(String(50), nullable=False)  # 'hint', 'attempt', 'clue', 'observation'
    discovery_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Context of discovery
    hint_level = Column(String(20), nullable=True)  # 'subtle', 'moderate', 'explicit' for hints
    was_successful = Column(Boolean, nullable=True)  # True if this led to discovery, None if pending
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    session = relationship("GameSession", backref="investigation_discoveries")

