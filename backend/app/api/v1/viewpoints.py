from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.viewpoint_service import ViewpointService
from app.services.llm_service import LLMService
from app.services.relationship_service import RelationshipService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.config import settings
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel

router = APIRouter(prefix="/viewpoints", tags=["viewpoints"])


class GetPerspectivesRequest(BaseModel):
    topic: str
    mentor_ids: List[str]
    current_mentor_id: Optional[str] = None


class MentorPerspectiveResponse(BaseModel):
    mentor_id: str
    mentor_name: str
    mentor_title: str
    perspective: str
    relationship_level: int
    understanding: int
    trust: int


class GetPerspectivesResponse(BaseModel):
    perspectives: List[MentorPerspectiveResponse]


@router.post("/{session_id}/get-perspectives", response_model=GetPerspectivesResponse)
async def get_perspectives(
    session_id: str,
    request: GetPerspectivesRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get perspectives from multiple mentors on a given topic.
    
    Args:
        session_id: The game session ID
        request: Request body with topic, mentor_ids, and optional current_mentor_id
    
    Returns:
        List of perspectives from selected mentors
    """
    try:
        # Validate topic
        if not request.topic or not request.topic.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Topic cannot be empty"
            )
        
        # Validate mentor IDs
        if not request.mentor_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one mentor must be selected"
            )
        
        # Initialize services
        llm_service = LLMService(api_key=settings.openai_api_key)
        relationship_service = RelationshipService(db)
        dialogue_repo = DialogueRepository(db)
        viewpoint_service = ViewpointService(
            llm_service=llm_service,
            relationship_service=relationship_service,
            dialogue_repo=dialogue_repo
        )
        
        # Get perspectives
        perspectives = await viewpoint_service.get_mentor_perspectives(
            session_id=UUID(session_id),
            topic=request.topic.strip(),
            mentor_ids=request.mentor_ids,
            current_mentor_id=request.current_mentor_id
        )
        
        if not perspectives:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate perspectives from any mentor"
            )
        
        # Convert to response model
        perspective_responses = [
            MentorPerspectiveResponse(
                mentor_id=p["mentor_id"],
                mentor_name=p["mentor_name"],
                mentor_title=p["mentor_title"],
                perspective=p["perspective"],
                relationship_level=p["relationship_level"],
                understanding=p["understanding"],
                trust=p["trust"]
            )
            for p in perspectives
        ]
        
        return GetPerspectivesResponse(perspectives=perspective_responses)
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting perspectives: {str(e)}"
        )

