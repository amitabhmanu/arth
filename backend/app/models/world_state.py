from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class WorldState(Base):
    __tablename__ = "world_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    global_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default={})
    consequence_queue = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="world_state")
    state_history = relationship("StateHistory", backref="world_state", cascade="all, delete-orphan")


class StateHistory(Base):
    __tablename__ = "state_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    world_state_id = Column(UUID(as_uuid=True), ForeignKey("world_states.id", ondelete="CASCADE"), nullable=False, index=True)
    change_type = Column(String(50), nullable=False, index=True)  # 'immediate', 'short_term', 'long_term', 'ripple'
    previous_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=True)
    new_state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False)
    trigger = Column(String(200), nullable=False)  # 'player_choice', 'time_passage', 'consequence_propagation'
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

