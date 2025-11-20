from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.narrative_content_service import NarrativeContentService
from app.database.repositories.session_repo import SessionRepository
from app.database.repositories.dialogue_repo import DialogueRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

router = APIRouter(prefix="/narrative", tags=["narrative"])

narrative_service = NarrativeContentService()


class TriggerDisruptionRequest(BaseModel):
    trigger_id: Optional[str] = None
    player_response: Optional[str] = None


class CompleteAct1Request(BaseModel):
    confirm: bool = True


class Act1StatusResponse(BaseModel):
    act1_completed: bool
    journey_begun: bool
    disruption_triggered: bool
    current_trigger: Optional[Dict[str, Any]] = None
    progress: Dict[str, Any]
    completion_requirements: Dict[str, Any]
    requirements_met: Dict[str, bool]


@router.get("/{session_id}/act1-status", response_model=Act1StatusResponse)
async def get_act1_status(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get Act I narrative status for a session"""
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
        
        game_state = session.game_state or {}
        act1_state = game_state.get("act1", {})
        
        # Get relationships to check progress
        relationship_repo = RelationshipRepository(db)
        relationships = await relationship_repo.get_all_by_session_id(UUID(session_id))
        relationship_list = [
            {
                "mentor_id": r.mentor_id,
                "relationship_level": r.relationship_level
            }
            for r in relationships
        ]
        
        # Get dialogue count
        dialogue_repo = DialogueRepository(db)
        dialogue_logs = await dialogue_repo.get_by_session_id(UUID(session_id))
        dialogue_count = len(dialogue_logs) if dialogue_logs else 0
        
        # Check completion requirements
        completion_check = narrative_service.check_act1_completion_requirements(
            game_state,
            relationship_list,
            dialogue_count
        )
        
        # Get current trigger if set
        current_trigger_id = act1_state.get("disruption_trigger_id")
        current_trigger = None
        if current_trigger_id:
            current_trigger = narrative_service.get_disruption_trigger(current_trigger_id)
        
        return Act1StatusResponse(
            act1_completed=act1_state.get("completed", False),
            journey_begun=act1_state.get("journey_begun", False),
            disruption_triggered=act1_state.get("disruption_triggered", False),
            current_trigger=current_trigger,
            progress={
                "mentors_met": len(relationship_list),
                "dialogue_exchanges": dialogue_count,
                "relationships": relationship_list
            },
            completion_requirements=completion_check.get("requirements_data", {}),
            requirements_met=completion_check.get("requirements", {})
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get Act I status: {str(e)}"
        )


@router.get("/disruption-triggers")
async def get_disruption_triggers(
    current_user: User = Depends(get_current_user)
):
    """Get all available disruption triggers"""
    triggers = narrative_service.get_all_disruption_triggers()
    return {"triggers": triggers}


@router.post("/{session_id}/trigger-disruption")
async def trigger_disruption(
    session_id: str,
    request: TriggerDisruptionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Trigger the disruption (start of Act I)"""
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
        
        game_state = session.game_state or {}
        act1_state = game_state.get("act1", {})
        
        # Check if already triggered
        if act1_state.get("disruption_triggered", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Disruption already triggered for this session"
            )
        
        # Get trigger
        trigger = narrative_service.get_disruption_trigger(request.trigger_id)
        if not trigger:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid trigger ID"
            )
        
        # Update game state
        act1_state["disruption_triggered"] = True
        act1_state["disruption_trigger_id"] = trigger.get("id")
        act1_state["disruption_triggered_at"] = str(datetime.now().isoformat())
        if request.player_response:
            act1_state["disruption_response"] = request.player_response
        
        game_state["act1"] = act1_state
        session.game_state = game_state
        
        await session_repo.update(session)
        await db.commit()
        
        return {
            "success": True,
            "trigger": trigger,
            "message": "Disruption triggered. Your journey begins."
        }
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
            detail=f"Failed to trigger disruption: {str(e)}"
        )


@router.post("/{session_id}/complete-act1")
async def complete_act1(
    session_id: str,
    request: CompleteAct1Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark Act I as complete and transition to Act II"""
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
        
        game_state = session.game_state or {}
        act1_state = game_state.get("act1", {})
        
        # Check if already completed
        if act1_state.get("completed", False):
            return {
                "success": True,
                "message": "Act I already completed",
                "transition": narrative_service.get_act1_transition_data()
            }
        
        # Get relationships to check progress
        relationship_repo = RelationshipRepository(db)
        relationships = await relationship_repo.get_all_by_session_id(UUID(session_id))
        relationship_list = [
            {
                "mentor_id": r.mentor_id,
                "relationship_level": r.relationship_level
            }
            for r in relationships
        ]
        
        # Get dialogue count
        dialogue_repo = DialogueRepository(db)
        dialogue_logs = await dialogue_repo.get_by_session_id(UUID(session_id))
        dialogue_count = len(dialogue_logs) if dialogue_logs else 0
        
        # Check completion requirements
        completion_check = narrative_service.check_act1_completion_requirements(
            game_state,
            relationship_list,
            dialogue_count
        )
        
        if not completion_check.get("met", False) and request.confirm:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Act I completion requirements not met: {completion_check}"
            )
        
        # Get transition data
        transition_data = narrative_service.get_act1_transition_data()
        if not transition_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Transition data not available"
            )
        
        # Update game state for Act I completion
        act1_state["completed"] = True
        act1_state["completion_date"] = datetime.now().isoformat()
        act1_state["mentors_met"] = [r["mentor_id"] for r in relationship_list]
        act1_state["relationships_formed"] = len(relationship_list)
        act1_state["choices_made"] = len(game_state.get("choices", []))
        
        # Initialize Act II
        act2_state = {
            "begun": True,
            "start_date": datetime.now().isoformat(),
            "unlocked_regions": ["mountain_monasteries", "coastal_cities", "open_grasslands"],
            "unlocked_features": [
                "regional_questlines",
                "cross_region_narrative",
                "advanced_synthesis_crises",
                "legacy_system",
                "creation_system"
            ]
        }
        
        game_state["act1"] = act1_state
        game_state["act2"] = act2_state
        session.game_state = game_state
        
        await session_repo.update(session)
        await db.commit()
        
        return {
            "success": True,
            "message": "Act I completed. Act II begins.",
            "transition": transition_data,
            "unlocks": act2_state.get("unlocked_features", [])
        }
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
            detail=f"Failed to complete Act I: {str(e)}"
        )

