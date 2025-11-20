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
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService
from app.services.consequence_service import ConsequenceService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.database.repositories.session_repo import SessionRepository
from app.config import settings
from typing import Optional, List, Dict, Any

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
    reasoning_text: Optional[str] = None  # Phase 4: Free-text reasoning analysis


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


class InitiateInteractionRequest(BaseModel):
    session_id: str
    mentor_id: str
    interaction_type: str
    player_input: str
    extracted_data: Optional[Dict[str, Any]] = None
    sequence_number: Optional[int] = None


class ExplainConceptRequest(BaseModel):
    session_id: str
    mentor_id: str
    concept: str
    complexity_level: Optional[str] = None  # 'beginner', 'intermediate', 'advanced'
    sequence_number: Optional[int] = None


class ConceptExplanationResponse(BaseModel):
    explanation: str
    complexity_level: str
    follow_up_questions: List[str]
    related_concepts: List[str]
    understanding_boost: int
    sequence_number: int


class ParseIntentRequest(BaseModel):
    session_id: str
    mentor_id: str
    player_input: str


class IntentParseResponse(BaseModel):
    interaction_type: str
    confidence: float
    extracted_data: Dict[str, Any]
    reasoning: str


def get_dialogue_service(db: AsyncSession = Depends(get_db)) -> DialogueService:
    """Dependency to get dialogue service"""
    from app.services.journal_service import JournalService
    from app.services.reasoning_service import ReasoningService
    from app.services.lens_service import LensService
    from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
    
    llm_service = LLMService(api_key=settings.openai_api_key)
    dialogue_repo = DialogueRepository(db)
    session_repo = SessionRepository(db)
    relationship_service = RelationshipService(db)
    profile_service = ProfileService(db)
    world_state_service = WorldStateService(db)
    region_service = RegionService(db)
    consequence_service = ConsequenceService(db, world_state_service, region_service)
    
    # Phase 4 services
    journal_repo = JournalRepository(db)
    reflection_prompt_repo = ReflectionPromptRepository(db)
    journal_service = JournalService(journal_repo, reflection_prompt_repo, llm_service)
    reasoning_service = ReasoningService(llm_service)
    
    # Phase 5: Lens service
    lens_service = LensService(session_repo)
    
    # Investigation service for philosophical challenges
    from app.services.investigation_service import InvestigationService
    from app.database.repositories.relationship_repo import RelationshipRepository
    relationship_repo = RelationshipRepository(db)
    investigation_service = InvestigationService(db, relationship_repo, journal_service)
    
    dialogue_service = DialogueService(
        llm_service, 
        dialogue_repo, 
        session_repo, 
        relationship_service, 
        profile_service,
        world_state_service=world_state_service,
        region_service=region_service,
        consequence_service=consequence_service,
        journal_service=journal_service,
        reasoning_service=reasoning_service,
        investigation_service=investigation_service
    )
    
    # Add lens service to dialogue service
    dialogue_service.lens_service = lens_service
    
    return dialogue_service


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
            choice_id=request.choice_id,
            reasoning_text=request.reasoning_text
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


@router.post("/initiate", response_model=DialogueResponse)
async def initiate_interaction(
    request: InitiateInteractionRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Initiate a proactive interaction with a mentor"""
    try:
        response = await dialogue_service.initiate_interaction(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            interaction_type=request.interaction_type,
            player_input=request.player_input,
            extracted_data=request.extracted_data,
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
            detail=f"Failed to initiate interaction: {str(e)}"
        )


@router.post("/explain-concept", response_model=ConceptExplanationResponse)
async def explain_concept(
    request: ExplainConceptRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Request a concept explanation at appropriate complexity level"""
    try:
        response = await dialogue_service.explain_concept(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            concept=request.concept,
            complexity_level=request.complexity_level,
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
            detail=f"Failed to explain concept: {str(e)}"
        )


@router.post("/parse-intent", response_model=IntentParseResponse)
async def parse_intent(
    request: ParseIntentRequest,
    current_user: User = Depends(get_current_user),
    dialogue_service: DialogueService = Depends(get_dialogue_service)
):
    """Parse player input to detect interaction intent"""
    try:
        response = await dialogue_service.parse_player_intent(
            session_id=request.session_id,
            mentor_id=request.mentor_id,
            player_input=request.player_input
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
            detail=f"Failed to parse intent: {str(e)}"
        )

