from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class RegionState(Base):
    __tablename__ = "region_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    region_id = Column(String(50), nullable=False, index=True)
    region_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default={})
    visual_changes = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="region_states")
    location_states = relationship("LocationState", backref="region_state", cascade="all, delete-orphan")


class LocationState(Base):
    __tablename__ = "location_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    region_state_id = Column(UUID(as_uuid=True), ForeignKey("region_states.id", ondelete="CASCADE"), nullable=False, index=True)
    location_id = Column(String(100), nullable=False)
    location_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

