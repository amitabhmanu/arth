from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.dialogue_service import DialogueService
from app.services.llm_service import LLMService
from app.services.relationship_service import RelationshipService
from app.services.profile_service import ProfileService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.database.repositories.session_repo import SessionRepository
from app.config import settings
from typing import Optional, List

router = APIRouter(prefix="/dialogue", tags=["dialogue"])


class StartDialogueRequest(BaseModel):
    session_id: str
    mentor_id: str
    context: Optional[str] = "first_meeting"


class RespondRequest(BaseModel):
    session_id: str
    mentor_id: str
    player_input: str
    input_type: str  # 'guided' or 'free_text'
    choice_id: Optional[str] = None
    sequence_number: int


class MoreOptionsRequest(BaseModel):
    session_id: str
    mentor_id: str
    sequence_number: int


class DialogueResponse(BaseModel):
    dialogue_id: str
    mentor_message: str
    options: List[dict]
    sequence_number: int
    metadata: dict


class DialogueHistoryItem(BaseModel):
    id: str
    mentor_id: str
    mentor_message: str
    player_input: Optional[str]
    input_type: str
    sequence_number: int
    created_at: str


def get_dialogue_service(db: AsyncSession = Depends(get_db)) -> DialogueService:
    """Dependency to get dialogue service"""
    llm_service = LLMService(api_key=settings.openai_api_key)
    dialogue_repo = DialogueRepository(db)
    session_repo = SessionRepository(db)
    relationship_service = RelationshipService(db)
    profile_service = ProfileService(db)
    return DialogueService(llm_service, dialogue_repo, session_repo, relationship_service, profile_service)


@router.post("/start", response_model=DialogueResponse)
async def start_dialogue(
    request: StartDialogueRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Start a dialogue with a mentor"""
    try:
        response = await dialogue_service.start_dialogue(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            context=request.context or "first_meeting"
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start dialogue: {str(e)}"
        )


@router.post("/respond", response_model=DialogueResponse)
async def respond(
    request: RespondRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Send player response and get mentor reply"""
    try:
        response = await dialogue_service.respond(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            player_input=request.player_input,
            input_type=request.input_type,
            sequence_number=request.sequence_number,
            choice_id=request.choice_id
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process response: {str(e)}"
        )


@router.post("/more-options", response_model=dict)
async def get_more_options(
    request: MoreOptionsRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Get additional response options for the current dialogue state"""
    try:
        response = await dialogue_service.get_more_options(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            sequence_number=request.sequence_number
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate more options: {str(e)}"
        )


@router.get("/{session_id}/history", response_model=List[DialogueHistoryItem])
async def get_dialogue_history(
    session_id: str,
    mentor_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dialogue history for a session"""
    from uuid import UUID
    from app.database.repositories.session_repo import SessionRepository
    
    # Verify session belongs to user
    session_repo = SessionRepository(db)
    session = await session_repo.get_by_id(UUID(session_id))
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Get dialogue history
    dialogue_repo = DialogueRepository(db)
    history = await dialogue_repo.get_history(UUID(session_id), mentor_id, limit, offset)
    
    return [
        {
            "id": str(log.id),
            "mentor_id": log.mentor_id,
            "mentor_message": log.mentor_message,
            "player_input": log.player_input,
            "input_type": log.input_type,
            "sequence_number": log.sequence_number,
            "created_at": log.created_at.isoformat()
        }
        for log in history
    ]

