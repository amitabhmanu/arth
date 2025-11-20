from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class PhilosophicalInvestigation(Base):
    __tablename__ = "philosophical_investigations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    investigation_id = Column(String(100), nullable=False, index=True)  # 'ship_of_theseus', etc.
    current_stage = Column(Integer, nullable=False, default=1)
    discovered_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    completed_at = Column(DateTime(timezone=True), nullable=True, index=True)
    discovery_context = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # How/where it was discovered
    discovery_hints_received = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # Hints that led to discovery
    player_insights = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    investigation_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    
    # Relationships
    session = relationship("GameSession", backref="philosophical_investigations")
    progress_stages = relationship("InvestigationProgress", back_populates="investigation", cascade="all, delete-orphan")


class InvestigationProgress(Base):
    __tablename__ = "investigation_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    investigation_id = Column(UUID(as_uuid=True), ForeignKey("philosophical_investigations.id", ondelete="CASCADE"), nullable=False, index=True)
    stage_number = Column(Integer, nullable=False)
    player_responses = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    mentor_perspectives_viewed = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    stage_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    investigation = relationship("PhilosophicalInvestigation", back_populates="progress_stages")

