from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.relationship_service import RelationshipService
from app.services.session_service import SessionService
from typing import List, Optional
from uuid import UUID

router = APIRouter(prefix="/relationships", tags=["relationships"])


class UpdateRelationshipRequest(BaseModel):
    mentor_id: str
    understanding_delta: int = Field(..., ge=-50, le=50, description="Delta must be between -50 and 50")
    trust_delta: int = Field(..., ge=-50, le=50, description="Delta must be between -50 and 50")
    impact_delta: int = Field(..., ge=-50, le=50, description="Delta must be between -50 and 50")
    trigger: str


class RelationshipResponse(BaseModel):
    id: str
    session_id: str
    mentor_id: str
    understanding_level: int
    trust_level: int
    impact_level: int
    relationship_level: int
    progression_history: List[dict]
    created_at: str
    updated_at: Optional[str]
    level_changed: Optional[bool] = False

    class Config:
        from_attributes = True


class RelationshipsListResponse(BaseModel):
    relationships: List[RelationshipResponse]


async def verify_session_ownership(
    session_id: str,
    user: User,
    db: AsyncSession
) -> bool:
    """Verify that the session belongs to the user"""
    session_service = SessionService(db)
    session = await session_service.get_session(session_id, user)
    return session is not None


@router.get("/{session_id}", response_model=RelationshipsListResponse)
async def get_relationships(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all relationships for a session"""
    # Verify session ownership
    if not await verify_session_ownership(session_id, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    service = RelationshipService(db)
    relationships = await service.get_all_relationships(UUID(session_id))
    
    return {
        "relationships": [
            {
                "id": str(rel.id),
                "session_id": str(rel.session_id),
                "mentor_id": rel.mentor_id,
                "understanding_level": rel.understanding_level,
                "trust_level": rel.trust_level,
                "impact_level": rel.impact_level,
                "relationship_level": rel.relationship_level,
                "progression_history": rel.progression_history or [],
                "created_at": rel.created_at.isoformat(),
                "updated_at": rel.updated_at.isoformat() if rel.updated_at else None
            }
            for rel in relationships
        ]
    }


@router.get("/{session_id}/{mentor_id}", response_model=RelationshipResponse)
async def get_relationship(
    session_id: str,
    mentor_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get relationship with a specific mentor"""
    # Verify session ownership
    if not await verify_session_ownership(session_id, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    service = RelationshipService(db)
    relationship = await service.get_relationship(UUID(session_id), mentor_id)
    
    if not relationship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relationship not found"
        )
    
    return {
        "id": str(relationship.id),
        "session_id": str(relationship.session_id),
        "mentor_id": relationship.mentor_id,
        "understanding_level": relationship.understanding_level,
        "trust_level": relationship.trust_level,
        "impact_level": relationship.impact_level,
        "relationship_level": relationship.relationship_level,
        "progression_history": relationship.progression_history or [],
        "created_at": relationship.created_at.isoformat(),
        "updated_at": relationship.updated_at.isoformat() if relationship.updated_at else None
    }


@router.post("/{session_id}/update", response_model=RelationshipResponse)
async def update_relationship(
    session_id: str,
    request: UpdateRelationshipRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update relationship after a dialogue exchange or choice"""
    # Verify session ownership
    if not await verify_session_ownership(session_id, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    service = RelationshipService(db)
    
    try:
        # Get previous relationship to check if level changed
        previous_relationship = await service.get_relationship(UUID(session_id), request.mentor_id)
        previous_level = previous_relationship.relationship_level if previous_relationship else 1
        
        relationship = await service.update_relationship(
            session_id=UUID(session_id),
            mentor_id=request.mentor_id,
            understanding_delta=request.understanding_delta,
            trust_delta=request.trust_delta,
            impact_delta=request.impact_delta,
            trigger=request.trigger
        )
        
        level_changed = relationship.relationship_level != previous_level
        
        return {
            "id": str(relationship.id),
            "session_id": str(relationship.session_id),
            "mentor_id": relationship.mentor_id,
            "understanding_level": relationship.understanding_level,
            "trust_level": relationship.trust_level,
            "impact_level": relationship.impact_level,
            "relationship_level": relationship.relationship_level,
            "progression_history": relationship.progression_history or [],
            "created_at": relationship.created_at.isoformat(),
            "updated_at": relationship.updated_at.isoformat() if relationship.updated_at else None,
            "level_changed": level_changed
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

