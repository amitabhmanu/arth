from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, CheckConstraint, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class Insight(Base):
    __tablename__ = "insights"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    insight_type = Column(String(50), nullable=False, index=True)  # 'pattern', 'contradiction', 'growth', 'alignment'
    insight_text = Column(Text, nullable=False)
    supporting_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    tags = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)
    confidence_score = Column(Float, nullable=True)
    generated_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    viewed_at = Column(DateTime(timezone=True), nullable=True, index=True)
    
    # Relationships
    session = relationship("GameSession", backref="insights")
    
    __table_args__ = (
        CheckConstraint('confidence_score >= 0 AND confidence_score <= 1', name='ck_insights_confidence_score'),
    )

