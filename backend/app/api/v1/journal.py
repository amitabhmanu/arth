from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.journal_service import JournalService
from app.services.llm_service import LLMService
from app.database.repositories.journal_repo import JournalRepository, ReflectionPromptRepository
from app.config import settings
from typing import Optional, List
from uuid import UUID

router = APIRouter(prefix="/journal", tags=["journal"])


class CreateEntryRequest(BaseModel):
    entry_type: str
    title: str
    content: str
    metadata: Optional[dict] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class UpdateEntryRequest(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class GenerateAutoEntryRequest(BaseModel):
    trigger: str
    context: dict


class CreateReflectionPromptRequest(BaseModel):
    prompt_text: str
    journal_entry_id: Optional[str] = None


class AnswerReflectionPromptRequest(BaseModel):
    player_response: str


def get_journal_service(db: AsyncSession = Depends(get_db)) -> JournalService:
    """Dependency to get journal service"""
    llm_service = LLMService(api_key=settings.openai_api_key)
    journal_repo = JournalRepository(db)
    reflection_prompt_repo = ReflectionPromptRepository(db)
    return JournalService(journal_repo, reflection_prompt_repo, llm_service)


@router.get("/{session_id}/entries")
async def get_entries(
    session_id: str,
    entry_type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: Optional[int] = Query(None),
    offset: int = Query(0),
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Get journal entries for a session"""
    try:
        tags_list = tags.split(",") if tags else None
        response = await journal_service.get_entries(
            session_id=UUID(session_id),
            entry_type=entry_type,
            category=category,
            tags=tags_list,
            search_query=search,
            limit=limit,
            offset=offset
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
            detail=f"Failed to get entries: {str(e)}"
        )


@router.post("/{session_id}/entries")
async def create_entry(
    session_id: str,
    request: CreateEntryRequest,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Create a new journal entry"""
    try:
        response = await journal_service.create_entry(
            session_id=UUID(session_id),
            entry_type=request.entry_type,
            title=request.title,
            content=request.content,
            metadata=request.metadata,
            tags=request.tags,
            category=request.category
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
            detail=f"Failed to create entry: {str(e)}"
        )


@router.get("/{session_id}/entries/{entry_id}")
async def get_entry(
    session_id: str,
    entry_id: str,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Get a single journal entry"""
    try:
        entry = await journal_service.get_entry(
            session_id=UUID(session_id),
            entry_id=UUID(entry_id)
        )
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        return entry
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get entry: {str(e)}"
        )


@router.put("/{session_id}/entries/{entry_id}")
async def update_entry(
    session_id: str,
    entry_id: str,
    request: UpdateEntryRequest,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Update a journal entry"""
    try:
        entry = await journal_service.update_entry(
            session_id=UUID(session_id),
            entry_id=UUID(entry_id),
            title=request.title,
            content=request.content,
            tags=request.tags,
            category=request.category
        )
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        return entry
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update entry: {str(e)}"
        )


@router.delete("/{session_id}/entries/{entry_id}")
async def delete_entry(
    session_id: str,
    entry_id: str,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Delete a journal entry"""
    try:
        success = await journal_service.delete_entry(
            session_id=UUID(session_id),
            entry_id=UUID(entry_id)
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        return {"success": True}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete entry: {str(e)}"
        )


@router.post("/{session_id}/auto-entry")
async def generate_auto_entry(
    session_id: str,
    request: GenerateAutoEntryRequest,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Generate an auto journal entry"""
    try:
        response = await journal_service.generate_auto_entry(
            session_id=UUID(session_id),
            trigger=request.trigger,
            context=request.context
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
            detail=f"Failed to generate entry: {str(e)}"
        )


@router.get("/{session_id}/reflection-prompts")
async def get_reflection_prompts(
    session_id: str,
    answered: Optional[bool] = Query(None),
    limit: Optional[int] = Query(None),
    offset: int = Query(0),
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Get reflection prompts for a session"""
    try:
        response = await journal_service.get_reflection_prompts(
            session_id=UUID(session_id),
            answered=answered,
            limit=limit,
            offset=offset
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
            detail=f"Failed to get prompts: {str(e)}"
        )


@router.post("/{session_id}/reflection-prompts")
async def create_reflection_prompt(
    session_id: str,
    request: CreateReflectionPromptRequest,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Create a reflection prompt"""
    try:
        journal_entry_id = UUID(request.journal_entry_id) if request.journal_entry_id else None
        response = await journal_service.create_reflection_prompt(
            session_id=UUID(session_id),
            prompt_text=request.prompt_text,
            journal_entry_id=journal_entry_id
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
            detail=f"Failed to create prompt: {str(e)}"
        )


@router.post("/{session_id}/reflection-prompts/{prompt_id}/answer")
async def answer_reflection_prompt(
    session_id: str,
    prompt_id: str,
    request: AnswerReflectionPromptRequest,
    current_user: User = Depends(get_current_user),
    journal_service: JournalService = Depends(get_journal_service)
):
    """Answer a reflection prompt"""
    try:
        response = await journal_service.answer_reflection_prompt(
            session_id=UUID(session_id),
            prompt_id=UUID(prompt_id),
            player_response=request.player_response
        )
        if not response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt not found"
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
            detail=f"Failed to answer prompt: {str(e)}"
        )

