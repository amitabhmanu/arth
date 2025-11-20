from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.database.repositories.npc_repo import NPCRepository, NPCRelationshipRepository, NPCInteractionRepository
from app.database.repositories.session_repo import SessionRepository
from app.services.npc_service import NPCService
from app.services.llm_service import LLMService
from app.config import settings
from typing import Optional, List, Dict, Any
from uuid import UUID

router = APIRouter(prefix="/npcs", tags=["npcs"])


class CreateNPCRequest(BaseModel):
    npc_id: str
    name: str
    npc_type: str
    region_id: Optional[str] = None
    location_id: Optional[str] = None
    personality: Optional[Dict[str, Any]] = None


class SimulateDialogueRequest(BaseModel):
    npc1_id: str
    npc2_id: str
    context: Optional[Dict[str, Any]] = None


@router.get("/{session_id}")
async def get_npcs(
    session_id: str,
    region_id: Optional[str] = None,
    npc_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all NPCs for a session"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        npc_repo = NPCRepository(db)
        relationship_repo = NPCRelationshipRepository(db)
        interaction_repo = NPCInteractionRepository(db)
        npc_service = NPCService(npc_repo, relationship_repo, interaction_repo)
        
        npcs = await npc_service.get_npcs(
            session_id=UUID(session_id),
            region_id=region_id,
            npc_type=npc_type
        )
        
        return npcs
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get NPCs: {str(e)}"
        )


@router.post("/{session_id}")
async def create_npc(
    session_id: str,
    request: CreateNPCRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new NPC"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        npc_repo = NPCRepository(db)
        relationship_repo = NPCRelationshipRepository(db)
        interaction_repo = NPCInteractionRepository(db)
        npc_service = NPCService(npc_repo, relationship_repo, interaction_repo)
        
        npc = await npc_service.create_npc(
            session_id=UUID(session_id),
            npc_id=request.npc_id,
            name=request.name,
            npc_type=request.npc_type,
            region_id=request.region_id,
            location_id=request.location_id,
            personality=request.personality
        )
        
        return npc
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create NPC: {str(e)}"
        )


@router.post("/{session_id}/simulate-dialogue")
async def simulate_npc_dialogue(
    session_id: str,
    request: SimulateDialogueRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Simulate a dialogue between two NPCs"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        npc_repo = NPCRepository(db)
        relationship_repo = NPCRelationshipRepository(db)
        interaction_repo = NPCInteractionRepository(db)
        llm_service = LLMService(api_key=settings.openai_api_key)
        npc_service = NPCService(npc_repo, relationship_repo, interaction_repo, llm_service)
        
        dialogue = await npc_service.simulate_npc_dialogue(
            session_id=UUID(session_id),
            npc1_id=UUID(request.npc1_id),
            npc2_id=UUID(request.npc2_id),
            context=request.context
        )
        
        return dialogue
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to simulate dialogue: {str(e)}"
        )


@router.get("/{session_id}/network")
async def get_relationship_network(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the complete NPC relationship network"""
    try:
        session_repo = SessionRepository(db)
        session = await session_repo.get_by_id(UUID(session_id))
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify session belongs to user
        if session.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Session does not belong to user"
            )
        
        npc_repo = NPCRepository(db)
        relationship_repo = NPCRelationshipRepository(db)
        interaction_repo = NPCInteractionRepository(db)
        npc_service = NPCService(npc_repo, relationship_repo, interaction_repo)
        
        network = await npc_service.get_relationship_network(UUID(session_id))
        
        return network
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get relationship network: {str(e)}"
        )

