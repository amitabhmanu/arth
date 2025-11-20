from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class Creation(Base):
    __tablename__ = "creations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    creation_type = Column(String(50), nullable=False, index=True)  # 'art', 'writing', 'structure', 'teaching', 'garden', 'music'
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    content = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Rich content data
    creation_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Additional metadata
    impact_score = Column(Float, nullable=True, default=0.0)  # Calculated impact on world/NPCs
    released = Column(String(10), nullable=False, default='draft')  # 'draft', 'released', 'abandoned'
    released_at = Column(DateTime(timezone=True), nullable=True)
    # Collaboration fields
    collaborators = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # List of collaborator IDs (mentors/NPCs)
    contributions = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Map of collaborator_id -> contribution details
    # Evolution tracking
    version = Column(String(20), nullable=False, default='1.0')  # Current version (e.g., '1.0', '1.1', '2.0')
    evolution_history = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # List of version changes
    evolution_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Evolution metadata (maturity, complexity, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="creations")
    creation_impacts = relationship("CreationImpact", back_populates="creation", cascade="all, delete-orphan")


class CreationImpact(Base):
    __tablename__ = "creation_impacts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creation_id = Column(UUID(as_uuid=True), ForeignKey("creations.id", ondelete="CASCADE"), nullable=False, index=True)
    npc_id = Column(String(100), nullable=True, index=True)  # Which NPC interacted with it
    region_id = Column(String(50), nullable=True, index=True)  # Which region it's in
    impact_type = Column(String(50), nullable=False)  # 'viewed', 'interpreted', 'modified', 'inspired', 'rejected'
    impact_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Details of the impact
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    creation = relationship("Creation", back_populates="creation_impacts")

