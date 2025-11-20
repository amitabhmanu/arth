from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.database.base import Base


class NPC(Base):
    __tablename__ = "npcs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    npc_id = Column(String(100), nullable=False, index=True)  # e.g., "merchant_1", "scholar_2"
    name = Column(String(200), nullable=False)
    npc_type = Column(String(50), nullable=False)  # 'merchant', 'scholar', 'traveler', 'guardian', etc.
    region_id = Column(String(50), nullable=True, index=True)
    location_id = Column(String(50), nullable=True)
    personality = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    state = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    npc_metadata = Column('metadata', JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="npcs")
    relationships = relationship("NPCRelationship", back_populates="npc", foreign_keys="[NPCRelationship.npc_id]", cascade="all, delete-orphan")
    interactions = relationship("NPCInteraction", back_populates="npc", cascade="all, delete-orphan")


class NPCRelationship(Base):
    __tablename__ = "npc_relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    npc_id = Column(UUID(as_uuid=True), ForeignKey("npcs.id", ondelete="CASCADE"), nullable=False, index=True)
    other_npc_id = Column(UUID(as_uuid=True), ForeignKey("npcs.id", ondelete="CASCADE"), nullable=False, index=True)
    relationship_type = Column(String(50), nullable=False)  # 'friend', 'rival', 'mentor', 'student', 'neutral', etc.
    relationship_level = Column(String(20), nullable=False, default="neutral")  # 'hostile', 'neutral', 'friendly', 'close'
    relationship_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("GameSession", backref="npc_relationships")
    npc = relationship("NPC", foreign_keys=[npc_id], back_populates="relationships")
    other_npc = relationship("NPC", foreign_keys=[other_npc_id])


class NPCInteraction(Base):
    __tablename__ = "npc_interactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    npc_id = Column(UUID(as_uuid=True), ForeignKey("npcs.id", ondelete="CASCADE"), nullable=False, index=True)
    interaction_type = Column(String(50), nullable=False)  # 'dialogue', 'trade', 'quest', 'conflict', etc.
    interaction_data = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=dict)
    participants = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=False, default=list)  # List of NPC IDs involved
    outcome = Column(JSONB().with_variant(JSON(), 'sqlite'), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    session = relationship("GameSession", backref="npc_interactions")
    npc = relationship("NPC", back_populates="interactions")

