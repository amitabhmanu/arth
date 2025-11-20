from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class Legacy(Base):
    __tablename__ = "legacy"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    legacy_type = Column(String(50), nullable=False, index=True)  # 'creation', 'teaching', 'relationship', 'community_structure'
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    source_id = Column(UUID(as_uuid=True), nullable=True)  # Reference to creation_id, relationship_id, etc.
    source_type = Column(String(50), nullable=True)  # 'creation', 'relationship', 'choice', etc.
    persistence_score = Column(Float, nullable=False, default=0.0)  # 0.0 to 1.0, how likely to persist
    mutation_history = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # How it has changed over time
    impact_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Impact on world/NPCs
    legacy_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Additional metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    last_updated = Column(DateTime(timezone=True), onupdate=func.now(), index=True)
    
    # Relationships
    session = relationship("GameSession", backref="legacy_items")

