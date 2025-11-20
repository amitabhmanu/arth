from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class NPCSchedule(Base):
    __tablename__ = "npc_schedules"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    npc_id = Column(UUID(as_uuid=True), ForeignKey("npcs.id", ondelete="CASCADE"), nullable=False, index=True)
    routine = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)  # Schedule for each phase
    current_location = Column(String(100), nullable=True)  # Current region_id:location_id
    current_phase = Column(String(20), nullable=False, default='morning')  # Current time phase
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    schedule_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="npc_schedules")
    npc = relationship("NPC", backref="schedule")

