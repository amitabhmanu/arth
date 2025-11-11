from typing import Optional, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.services.relationship_service import RelationshipService
from app.services.profile_service import ProfileService
from app.services.narrative_content_service import NarrativeContentService
from app.services.questline_service import QuestlineService
from app.services.choice_impact_service import ChoiceImpactService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.database.repositories.session_repo import SessionRepository
from app.database.repositories.choice_repo import ChoiceRepository
from app.config import settings
from datetime import datetime
from uuid import UUID


class DialogueService:
    def __init__(
        self,
        llm_service: LLMService,
        dialogue_repo: DialogueRepository,
        session_repo: SessionRepository,
        relationship_service: RelationshipService,
        profile_service: ProfileService
    ):
        self.llm_service = llm_service
        self.dialogue_repo = dialogue_repo
        self.session_repo = session_repo
        self.relationship_service = relationship_service
        self.profile_service = profile_service
        self.narrative_content = NarrativeContentService()
        self.questline_service = QuestlineService()
        self.choice_impact_service = ChoiceImpactService(relationship_service, profile_service)
    
    async def start_dialogue(
        self,
        session_id: str,
        mentor_id: str,
        context: str = "first_meeting"
    ) -> dict:
        """Start a dialogue with a mentor (or continue if already started)"""
        # Load session
        session = await self.session_repo.get_by_id(UUID(session_id))
        if not session:
            raise ValueError("Session not found")
        
        # Get relationship context
        relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        
        # Determine context based on narrative state
        dialogue_context = context
        if not relationship:
            # First meeting - use introduction context
            introduction = self.narrative_content.get_introduction(mentor_id)
            if introduction:
                dialogue_context = introduction.get("context", f"first_meeting_{mentor_id}")
        else:
            # Check for available questlines
            game_state = session.game_state or {}
            completed_beats = game_state.get("completed_questline_beats", [])
            active_questline = game_state.get("active_questlines", {}).get(mentor_id)
            
            if active_questline:
                # Continue questline
                next_beat = self.questline_service.get_next_beat(
                    mentor_id, active_questline, completed_beats
                )
                if next_beat:
                    dialogue_context = next_beat.get("context", "continue")
            else:
                # Check for available questlines to start
                available = self.questline_service.get_available_questlines(
                    mentor_id, relationship.relationship_level
                )
                if available:
                    # Start first available questline
                    questline_id = available[0]["id"]
                    next_beat = self.questline_service.get_next_beat(
                        mentor_id, questline_id, []
                    )
                    if next_beat:
                        dialogue_context = next_beat.get("context", "continue")
                        # Mark questline as active in game state
                        if "active_questlines" not in game_state:
                            game_state["active_questlines"] = {}
                        game_state["active_questlines"][mentor_id] = questline_id
        
        # Build cross-mentor context for Level 3+ relationships
        cross_mentor_context = {}
        if relationship and relationship.relationship_level >= 3:
            cross_mentor_context = await self._build_cross_mentor_context(
                UUID(session_id), mentor_id
            )
        
        # Load dialogue history
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id)
        
        # Format history for LLM
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in history
        ]
        
        # Get next sequence number
        current_sequence = await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id)
        next_sequence = current_sequence + 1
        
        # Build enhanced context with relationship info
        relationship_level = relationship.relationship_level if relationship else 1
        understanding = relationship.understanding_level if relationship else 0
        trust = relationship.trust_level if relationship else 0
        
        # Generate initial dialogue with relationship-aware context
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input="",  # Initial greeting
            context=dialogue_context,
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=response["mentor_message"],
            player_input="",
            input_type="none",
            sequence_number=next_sequence,
            llm_metadata=response.get("metadata", {})
        )
        
        # Update session
        game_state = session.game_state
        game_state["currentMentor"] = mentor_id
        game_state["dialogueState"]["currentSequence"] = next_sequence
        game_state["dialogueState"]["lastMentorMessage"] = response["mentor_message"]
        
        await self.session_repo.update(UUID(session_id), {
            "game_state": game_state,
            "current_mentor_id": mentor_id
        })
        
        # Build relationship context for response
        relationship_context = {
            "mentor_id": mentor_id,
            "relationship_level": relationship_level,
            "understanding": understanding,
            "trust": trust,
            "impact": relationship.impact_level if relationship else 0
        }
        
        return {
            "dialogue_id": str(UUID(session_id)),
            "mentor_message": response["mentor_message"],
            "options": response["options"],
            "sequence_number": next_sequence,
            "relationship_context": relationship_context,
            "metadata": response.get("metadata", {})
        }
    
    async def respond(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        input_type: str,
        sequence_number: int,
        choice_id: Optional[str] = None
    ) -> dict:
        """Process player response and generate mentor reply"""
        # Validate sequence
        session = await self.session_repo.get_by_id(UUID(session_id))
        if not session:
            raise ValueError("Session not found")
        
        # Get current relationship to track changes
        previous_relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        previous_understanding = previous_relationship.understanding_level if previous_relationship else 0
        previous_trust = previous_relationship.trust_level if previous_relationship else 0
        previous_impact = previous_relationship.impact_level if previous_relationship else 0
        previous_level = previous_relationship.relationship_level if previous_relationship else 1
        
        # Get current sequence from game_state or dialogue history
        current_sequence = session.game_state.get("dialogueState", {}).get("currentSequence", 0)
        if current_sequence == 0:
            # Fallback to latest sequence from dialogue history
            current_sequence = await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id)
        
        # Use the current_sequence for the response (the sequence we're responding to)
        # The frontend sends the sequence of the message with options, which should match current_sequence
        # But we'll be lenient and use current_sequence if there's a mismatch
        if sequence_number != current_sequence:
            # Log the mismatch but use current_sequence for processing
            # This handles cases where game_state and dialogue history are slightly out of sync
            pass  # We'll use current_sequence for the response
        
        # Get current context for choice impact calculation
        game_state = session.game_state or {}
        active_questline = game_state.get("active_questlines", {}).get(mentor_id)
        current_context = "continue"
        if active_questline:
            completed_beats = game_state.get("completed_questline_beats", [])
            current_beat = self.questline_service.get_next_beat(
                mentor_id, active_questline, completed_beats
            )
            if current_beat:
                current_context = current_beat.get("context", "continue")
        
        # Check for significant choice impact
        significant_impact = self.choice_impact_service.get_significant_choice_impact(
            player_input, mentor_id, current_context
        )
        
        if significant_impact:
            # Use significant choice impact
            relationship_impact = significant_impact.get("relationship", {})
            profile_impact = significant_impact.get("profile", {})
            base_understanding_delta = relationship_impact.get("understanding_delta", 3)
            base_trust_delta = relationship_impact.get("trust_delta", 2)
            base_impact_delta = relationship_impact.get("impact_delta", 4)
        else:
            # Calculate default impact
            relationship_impact = await self.choice_impact_service.calculate_relationship_impact(
                player_input, mentor_id, previous_level, current_context
            )
            base_understanding_delta = relationship_impact.get("understanding_delta", 3)
            base_trust_delta = relationship_impact.get("trust_delta", 2)
            base_impact_delta = relationship_impact.get("impact_delta", 4)
            profile_impact = await self.choice_impact_service.calculate_profile_impact(
                player_input, mentor_id, current_context
            )
        
        # Analyze choice impact on profile (use significant choice profile impact if available)
        if significant_impact and profile_impact:
            # Use significant choice profile impact
            impact_analysis = {
                "alignment_changes": profile_impact,
                "pattern_detected": None
            }
        else:
            # Use ProfileService for analysis
            impact_analysis = await self.profile_service.analyze_choice(
                session_id=UUID(session_id),
                choice_text=player_input,
                choice_type=input_type,
                context=current_context,
                mentor_id=mentor_id
            )
        
        # Update relationship based on choice
        relationship_update = await self.relationship_service.update_relationship(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            understanding_delta=base_understanding_delta,
            trust_delta=base_trust_delta,
            impact_delta=base_impact_delta,
            trigger="dialogue_exchange"
        )
        
        # Get updated relationship for context
        relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        
        # Check for relationship level progression
        new_level = relationship.relationship_level if relationship else 1
        level_changed = new_level > previous_level
        progression_moment = None
        if level_changed:
            progression_moment = self.narrative_content.get_progression_moment(
                mentor_id, previous_level, new_level
            )
        
        # Track questline beat completion if in active questline
        beat_completed = False
        if active_questline:
            completed_beats = game_state.get("completed_questline_beats", [])
            current_beat = self.questline_service.get_next_beat(
                mentor_id, active_questline, completed_beats
            )
            if current_beat:
                beat_id = current_beat.get("id")
                # Mark beat as completed
                if "completed_questline_beats" not in game_state:
                    game_state["completed_questline_beats"] = []
                if beat_id not in game_state["completed_questline_beats"]:
                    game_state["completed_questline_beats"].append(beat_id)
                    beat_completed = True
                
                # Check if questline is complete
                next_beat = self.questline_service.get_next_beat(
                    mentor_id, active_questline, game_state["completed_questline_beats"]
                )
                if not next_beat:
                    # Questline complete, remove from active
                    if "active_questlines" in game_state:
                        game_state["active_questlines"].pop(mentor_id, None)
        
        # Build cross-mentor context for Level 3+ relationships
        cross_mentor_context = {}
        if relationship and relationship.relationship_level >= 3:
            cross_mentor_context = await self._build_cross_mentor_context(
                UUID(session_id), mentor_id
            )
        
        # Load dialogue history
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id)
        
        # Format history for LLM
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in history
        ]
        
        # Build relationship context for LLM
        relationship_level = relationship.relationship_level if relationship else 1
        understanding = relationship.understanding_level if relationship else 0
        trust = relationship.trust_level if relationship else 0
        
        # Determine dialogue context
        dialogue_context = current_context
        if progression_moment:
            dialogue_context = progression_moment.get("context", "continue")
        elif beat_completed and active_questline:
            # Check for next beat in questline
            completed_beats = game_state.get("completed_questline_beats", [])
            next_beat = self.questline_service.get_next_beat(
                mentor_id, active_questline, completed_beats
            )
            if next_beat:
                dialogue_context = next_beat.get("context", "continue")
        
        # Generate response with relationship context
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input=player_input,
            context=dialogue_context,
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context
        )
        
        # Use current_sequence (the sequence we're responding to) and increment for the response
        # If sequence_number was provided and different, we still use current_sequence
        next_sequence = current_sequence + 1
        
        # Save choice log
        # We need to get the session from one of the repos - they all share the same session
        from app.database.repositories.choice_repo import ChoiceRepository
        choice_repo = ChoiceRepository(self.session_repo.session)
        await choice_repo.create(
            session_id=UUID(session_id),
            choice_id=choice_id or f"choice_{next_sequence}",
            choice_text=player_input,
            choice_type=input_type,
            context=f"dialogue_with_{mentor_id}",
            impact_data={
                "relationship_changes": {
                    "understanding_delta": base_understanding_delta,
                    "trust_delta": base_trust_delta,
                    "impact_delta": base_impact_delta
                },
                "alignment_changes": impact_analysis["alignment_changes"],
                "pattern_detected": impact_analysis["pattern_detected"]
            }
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=response["mentor_message"],
            player_input=player_input,
            input_type=input_type,
            choice_data={"choice_id": choice_id} if choice_id else None,
            sequence_number=next_sequence,
            llm_metadata=response.get("metadata", {})
        )
        
        # Update session
        game_state = session.game_state or {}
        
        # Initialize questline tracking if not present
        if "active_questlines" not in game_state:
            game_state["active_questlines"] = {}
        if "completed_questline_beats" not in game_state:
            game_state["completed_questline_beats"] = []
        
        # Initialize dialogueState if not present
        if "dialogueState" not in game_state:
            game_state["dialogueState"] = {}
        game_state["dialogueState"]["currentSequence"] = next_sequence
        game_state["dialogueState"]["lastMentorMessage"] = response["mentor_message"]
        game_state["dialogueState"]["lastPlayerInput"] = player_input
        
        # Update relationships in game_state
        if "relationships" not in game_state:
            game_state["relationships"] = {}
        if mentor_id not in game_state["relationships"]:
            game_state["relationships"][mentor_id] = {}
        game_state["relationships"][mentor_id] = {
            "mentorId": mentor_id,
            "understanding": relationship.understanding_level,
            "trust": relationship.trust_level,
            "impact": relationship.impact_level,
            "level": relationship.relationship_level,
            "lastUpdated": relationship.updated_at.isoformat() if relationship.updated_at else datetime.utcnow().isoformat(),
            "progressionHistory": relationship.progression_history or []
        }
        
        # Update philosophical profile in game_state
        profile = await self.profile_service.get_profile(UUID(session_id))
        if profile:
            if "philosophicalProfile" not in game_state:
                game_state["philosophicalProfile"] = {}
            game_state["philosophicalProfile"] = {
                "alignmentScores": profile.alignment_scores or {},
                "choicePatterns": profile.choice_patterns or [],
                "dominantTraditions": profile.dominant_traditions or [],
                "lastUpdated": profile.updated_at.isoformat() if profile.updated_at else datetime.utcnow().isoformat()
            }
        
        # Add choice to history
        if "choices" not in game_state:
            game_state["choices"] = []
        if choice_id:
            game_state["choices"].append({
                "id": choice_id,
                "type": input_type,
                "choiceText": player_input,
                "timestamp": datetime.utcnow().isoformat(),
                "context": f"dialogue_with_{mentor_id}"
            })
        
        await self.session_repo.update(UUID(session_id), {"game_state": game_state})
        
        # Calculate relationship update deltas
        understanding_delta = relationship.understanding_level - previous_understanding
        trust_delta = relationship.trust_level - previous_trust
        impact_delta = relationship.impact_level - previous_impact
        level_changed = relationship.relationship_level != previous_level
        
        return {
            "dialogue_id": str(UUID(session_id)),
            "mentor_message": response["mentor_message"],
            "options": response["options"],
            "sequence_number": next_sequence,
            "relationship_update": {
                "understanding_delta": understanding_delta,
                "trust_delta": trust_delta,
                "impact_delta": impact_delta,
                "level_changed": level_changed
            },
            "profile_update": {
                "alignment_changes": impact_analysis["alignment_changes"]
            },
            "metadata": response.get("metadata", {})
        }
    
    async def get_more_options(
        self,
        session_id: str,
        mentor_id: str,
        sequence_number: int
    ) -> dict:
        """Generate additional response options for the current dialogue state"""
        from uuid import UUID
        
        # Load session
        session = await self.session_repo.get_by_id(UUID(session_id))
        if not session:
            raise ValueError("Session not found")
        
        # Verify sequence - get from game_state or dialogue history
        current_sequence = session.game_state.get("dialogueState", {}).get("currentSequence", 0)
        if current_sequence == 0:
            # Fallback to latest sequence from dialogue history
            current_sequence = await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id)
        
        # Allow sequence to match current_sequence (for getting options for current message)
        if sequence_number != current_sequence and sequence_number != (current_sequence - 1):
            raise ValueError(f"Sequence mismatch: expected {current_sequence}, got {sequence_number}")
        
        # Get the last mentor message from game_state or dialogue history
        last_message = session.game_state.get("dialogueState", {}).get("lastMentorMessage", "")
        
        # Get current options from the latest dialogue log
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id, limit=1)
        if not history:
            raise ValueError("No dialogue history found")
        
        # If last_message is not in game_state, get it from the latest dialogue log
        if not last_message:
            last_message = history[0].mentor_message
            if not last_message:
                raise ValueError("No current mentor message found in dialogue history")
        
        # Get existing options - we'll need to reconstruct them from the last response
        # For now, we'll get them from the game state or generate fresh ones
        # Load full dialogue history for context
        full_history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id)
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in full_history
        ]
        
        # Get existing options - we'll need to get them from the current message
        # For now, pass empty list and let LLM generate fresh options
        # The LLM will generate options based on the mentor message
        existing_options = []
        
        # Generate more options
        additional_options = await self.llm_service.generate_more_options(
            mentor_id=mentor_id,
            mentor_message=last_message,
            existing_options=existing_options,
            conversation_history=conversation_history
        )
        
        return {
            "additional_options": additional_options,
            "sequence_number": sequence_number
        }
    
    async def _build_cross_mentor_context(
        self,
        session_id: UUID,
        current_mentor_id: str
    ) -> Dict[str, str]:
        """Get summaries of conversations with other mentors for cross-mentor references"""
        all_relationships = await self.relationship_service.get_all_relationships(session_id)
        other_mentors = [
            {
                "mentor_id": r.mentor_id,
                "relationship_level": r.relationship_level
            }
            for r in all_relationships if r.mentor_id != current_mentor_id
        ]
        
        # Use NarrativeContentService to get cross-mentor reference templates
        context = self.narrative_content.get_cross_mentor_context(
            current_mentor_id,
            other_mentors,
            min_level=3
        )
        
        # If no narrative templates available, fall back to dialogue summaries
        if not context:
            summaries = {}
            for relationship in all_relationships:
                if relationship.mentor_id != current_mentor_id and relationship.relationship_level >= 2:
                    # Get recent dialogue with this mentor
                    recent_dialogue = await self.dialogue_repo.get_recent(
                        session_id, relationship.mentor_id, limit=3
                    )
                    summaries[relationship.mentor_id] = self._summarize_dialogue(recent_dialogue)
            return summaries
        
        return context
    
    def _summarize_dialogue(self, dialogue_logs: List) -> str:
        """Summarize recent dialogue for cross-mentor references"""
        if not dialogue_logs:
            return "No recent conversation."
        
        # Get the most recent mentor message
        if dialogue_logs:
            latest = dialogue_logs[0]  # Already sorted by desc sequence
            return f"Recent topic: {latest.mentor_message[:100]}..." if latest.mentor_message else "No recent conversation."
        
        return "No recent conversation."
    
    def _get_tradition_for_mentor(self, mentor_id: str) -> str:
        """Map mentor ID to philosophical tradition"""
        mapping = {
            "marcus": "stoicism",
            "kenji": "buddhism",
            "sage": "existentialism",
            "lin": "confucianism"
        }
        return mapping.get(mentor_id, "unknown")

