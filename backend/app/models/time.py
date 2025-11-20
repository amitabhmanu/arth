from sqlalchemy import Column, String, DateTime, ForeignKey, Date, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class TimeAllocation(Base):
    __tablename__ = "time_allocations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    allocation_date = Column(Date, nullable=False, index=True)
    total_attention_points = Column(Integer, nullable=False, default=7)  # Increased from 5
    used_attention_points = Column(Integer, nullable=False, default=0)
    activities = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="time_allocations")

