from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class TimeOfDay(Base):
    __tablename__ = "time_of_day"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    current_phase = Column(String(20), nullable=False, default='morning')  # 'morning', 'afternoon', 'evening', 'night'
    day_number = Column(Integer, nullable=False, default=1)  # Which day in the game
    phase_number = Column(Integer, nullable=False, default=0)  # Which phase within the day (0-3)
    phase_started_at = Column(DateTime(timezone=True), server_default=func.now())
    activities_in_phase = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # Activities performed in current phase
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="time_of_day")

