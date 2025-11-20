from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.questline_service import QuestlineService
from app.database.repositories.relationship_repo import RelationshipRepository
from app.database.repositories.session_repo import SessionRepository
from typing import Optional, List
from uuid import UUID

router = APIRouter(prefix="/questlines", tags=["questlines"])


@router.get("/{session_id}/available")
async def get_available_questlines(
    session_id: str,
    mentor_id: Optional[str] = Query(None, description="Filter by mentor ID"),
    region_id: Optional[str] = Query(None, description="Filter by region ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get available questlines for a session"""
    try:
        questline_service = QuestlineService()
        relationship_repo = RelationshipRepository(db)
        session_repo = SessionRepository(db)
        
        # Get session to get current region
        session = await session_repo.get_by_id(UUID(session_id))
        current_region_id = session.current_region_id if session else None
        
        # Get all relationships for the session
        relationships = await relationship_repo.get_all(UUID(session_id))
        relationship_map = {str(r.mentor_id): r for r in relationships}
        
        # Calculate average relationship level for regional questlines
        # Use max level if available, otherwise default to 1
        relationship_level = 1
        if relationships:
            levels = [r.understanding_level or 1 for r in relationships]
            relationship_level = max(levels) if levels else 1
        
        available_questlines = []
        
        # Get mentor questlines
        if not mentor_id:
            # Get questlines for all mentors
            for mentor_id_str, relationship in relationship_map.items():
                level = relationship.understanding_level or 1
                mentor_questlines = questline_service.get_available_questlines(
                    mentor_id_str,
                    level
                )
                for ql in mentor_questlines:
                    ql["mentor_id"] = mentor_id_str
                    ql["questline_type"] = "mentor"
                    available_questlines.append(ql)
        else:
            relationship = relationship_map.get(mentor_id)
            if relationship:
                level = relationship.understanding_level or 1
                mentor_questlines = questline_service.get_available_questlines(
                    mentor_id,
                    level
                )
                for ql in mentor_questlines:
                    ql["mentor_id"] = mentor_id
                    ql["questline_type"] = "mentor"
                    available_questlines.append(ql)
        
        # Get regional questlines
        if region_id:
            regional_questlines = questline_service.get_regional_questlines(
                region_id,
                relationship_level,
                current_region_id
            )
            for ql in regional_questlines:
                ql["region_id"] = region_id
                ql["questline_type"] = "regional"
                available_questlines.append(ql)
        else:
            # Get all regional questlines - iterate through known regions
            # For now, we'll use a default set of regions or skip this
            # Regional questlines require a specific region_id
            pass
        
        # Get multi-mentor questlines
        # Convert relationships to dict format expected by the method
        relationships_dict = {
            str(r.mentor_id): r.understanding_level or 1 
            for r in relationships
        }
        multi_mentor_questlines = questline_service.get_multi_mentor_questlines(
            relationships_dict
        )
        for ql in multi_mentor_questlines:
            ql["questline_type"] = "multi_mentor"
            available_questlines.append(ql)
        
        return {
            "questlines": available_questlines,
            "total": len(available_questlines)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get questlines: {str(e)}"
        )


@router.get("/{session_id}/mentor/{mentor_id}")
async def get_mentor_questlines(
    session_id: str,
    mentor_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get questlines for a specific mentor"""
    try:
        questline_service = QuestlineService()
        relationship_repo = RelationshipRepository(db)
        
        relationship = await relationship_repo.get_by_mentor(
            UUID(session_id),
            mentor_id
        )
        
        if not relationship:
            level = 1
        else:
            level = relationship.understanding_level or 1
        
        questlines = questline_service.get_available_questlines(mentor_id, level)
        
        return {
            "mentor_id": mentor_id,
            "relationship_level": level,
            "questlines": questlines
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get mentor questlines: {str(e)}"
        )


@router.get("/{session_id}/regional/{region_id}")
async def get_regional_questlines(
    session_id: str,
    region_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get questlines for a specific region"""
    try:
        questline_service = QuestlineService()
        relationship_repo = RelationshipRepository(db)
        session_repo = SessionRepository(db)
        
        # Get session to get current region
        session = await session_repo.get_by_id(UUID(session_id))
        current_region_id = session.current_region_id if session else None
        
        # Get all relationships to calculate relationship level
        relationships = await relationship_repo.get_all(UUID(session_id))
        relationship_level = 1
        if relationships:
            levels = [r.understanding_level or 1 for r in relationships]
            relationship_level = max(levels) if levels else 1
        
        questlines = questline_service.get_regional_questlines(
            region_id,
            relationship_level,
            current_region_id
        )
        
        return {
            "region_id": region_id,
            "questlines": questlines
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get regional questlines: {str(e)}"
        )


@router.get("/{session_id}/multi-mentor")
async def get_multi_mentor_questlines(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get multi-mentor questlines"""
    try:
        questline_service = QuestlineService()
        relationship_repo = RelationshipRepository(db)
        
        # Get all relationships for the session
        relationships = await relationship_repo.get_all(UUID(session_id))
        
        # Convert relationships to dict format expected by the method
        relationships_dict = {
            str(r.mentor_id): r.understanding_level or 1 
            for r in relationships
        }
        
        questlines = questline_service.get_multi_mentor_questlines(relationships_dict)
        
        return {
            "questlines": questlines
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get multi-mentor questlines: {str(e)}"
        )


@router.get("/{session_id}/beat/{questline_id}")
async def get_questline_beat(
    session_id: str,
    questline_id: str,
    beat_id: Optional[str] = Query(None, description="Specific beat ID"),
    questline_type: Optional[str] = Query(None, description="Type: mentor, regional, or multi_mentor"),
    mentor_id: Optional[str] = Query(None, description="Mentor ID (required for mentor questlines)"),
    region_id: Optional[str] = Query(None, description="Region ID (required for regional questlines)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific questline beat"""
    try:
        questline_service = QuestlineService()
        session_repo = SessionRepository(db)
        
        # Get session to access game state for completed beats
        session = await session_repo.get_by_id(UUID(session_id))
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Get completed beats from game state (default to empty list)
        game_state = session.game_state or {}
        completed_beats = game_state.get("completed_questline_beats", [])
        
        beat = None
        
        if questline_type == "regional":
            # Regional questlines need region_id
            if not region_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="region_id is required for regional questlines"
                )
            # Regional beat method doesn't support beat_id, only completed_beats
            beat = questline_service.get_regional_beat(
                region_id,
                questline_id,
                completed_beats
            )
        elif questline_type == "multi_mentor":
            # Multi-mentor beat method doesn't support beat_id, only completed_beats
            current_mentor_id = session.current_mentor_id
            beat = questline_service.get_multi_mentor_beat(
                questline_id,
                completed_beats,
                current_mentor_id
            )
        else:
            # Default to mentor questline - need mentor_id
            if not mentor_id:
                # Try to get from session's current mentor
                mentor_id = session.current_mentor_id
                if not mentor_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="mentor_id is required for mentor questlines"
                    )
            
            if beat_id:
                # Get specific beat by ID
                beat = questline_service.get_beat_by_id(
                    mentor_id,
                    questline_id,
                    beat_id
                )
            else:
                # Get next available beat
                beat = questline_service.get_next_beat(
                    mentor_id,
                    questline_id,
                    completed_beats
                )
                # If no beat found, try to get the first beat by sequence as fallback
                if not beat:
                    # Directly access the questline data from the service
                    questline_data = questline_service.questlines.get(mentor_id, {}).get(questline_id)
                    if questline_data and questline_data.get("beats"):
                        # Get the first beat (lowest sequence number)
                        beats = questline_data.get("beats", [])
                        if beats:
                            # Sort by sequence and get the first one without requires_choice or with met requirements
                            sorted_beats = sorted(beats, key=lambda b: b.get("sequence", 999))
                            for b in sorted_beats:
                                requires = b.get("requires_choice")
                                if not requires or requires in completed_beats:
                                    beat = b
                                    break
                            # If still no beat, just return the first one
                            if not beat and sorted_beats:
                                beat = sorted_beats[0]
        
        if not beat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Questline beat not found"
            )
        
        # Transform beat to match frontend expectations
        # The JSON structure has: id, sequence, context, mentor_message_template, relationship_impact, unlocks_next, requires_choice
        # Frontend expects: id, title, description, dialogue, choices, requirements, next_beat_id
        
        context_str = beat.get("context", "")
        # Convert context like "teaching_control_intro" to "Control Intro" or "Teaching Control Intro"
        title = beat.get("title")
        if not title and context_str:
            # Remove common prefixes and format
            title = context_str.replace("_", " ")
            # Remove "teaching" prefix if present
            if title.startswith("teaching "):
                title = title[9:]  # Remove "teaching "
            elif title.startswith("teaching"):
                title = title[8:]  # Remove "teaching"
            title = title.strip().title()
            if not title:
                title = f"Beat {beat.get('sequence', '')}"
        
        description = beat.get("description")
        if not description:
            # Use a generic description based on context
            if "intro" in context_str.lower():
                description = "Introduction to this concept"
            elif "deep" in context_str.lower() or "advanced" in context_str.lower():
                description = "Deeper exploration"
            elif "application" in context_str.lower() or "practice" in context_str.lower():
                description = "Practical application"
            else:
                description = f"Sequence {beat.get('sequence', '')} of this questline"
        
        dialogue = beat.get("dialogue") or beat.get("mentor_message_template", "")
        
        transformed_beat = {
            "id": beat.get("id", ""),
            "title": title or "Beat",
            "description": description,
            "dialogue": dialogue,
            "choices": beat.get("choices", []),
            "requirements": beat.get("requirements") or {
                "requires_choice": beat.get("requires_choice"),
                "sequence": beat.get("sequence")
            },
            "next_beat_id": beat.get("next_beat_id") or beat.get("unlocks_next"),
            "context": context_str,
            "sequence": beat.get("sequence"),
            "relationship_impact": beat.get("relationship_impact", {})
        }
        
        return transformed_beat
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get questline beat: {str(e)}"
        )


