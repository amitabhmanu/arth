from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.services.relationship_service import RelationshipService
from app.services.profile_service import ProfileService
from app.services.narrative_content_service import NarrativeContentService
from app.services.questline_service import QuestlineService
from app.services.choice_impact_service import ChoiceImpactService
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService
from app.services.consequence_service import ConsequenceService
from app.services.journal_service import JournalService
from app.services.reasoning_service import ReasoningService
from app.services.lens_service import LensService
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
        profile_service: ProfileService,
        world_state_service: Optional[WorldStateService] = None,
        region_service: Optional[RegionService] = None,
        consequence_service: Optional[ConsequenceService] = None,
        journal_service: Optional[JournalService] = None,
        reasoning_service: Optional[ReasoningService] = None,
        investigation_service: Optional[Any] = None
    ):
        self.llm_service = llm_service
        self.dialogue_repo = dialogue_repo
        self.session_repo = session_repo
        self.relationship_service = relationship_service
        self.profile_service = profile_service
        self.world_state_service = world_state_service
        self.region_service = region_service
        self.consequence_service = consequence_service
        self.journal_service = journal_service
        self.reasoning_service = reasoning_service
        self.investigation_service = investigation_service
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
        
        # Determine context based on narrative state and Act I progress
        game_state = session.game_state or {}
        act1_state = game_state.get("act1", {})
        
        dialogue_context = context
        if not relationship:
            # First meeting - check for Act I first encounter
            if act1_state.get("disruption_triggered", False) and not act1_state.get("journey_begun", False):
                # Act I first encounter
                first_encounter = self.narrative_content.get_first_encounter(mentor_id)
                if first_encounter:
                    dialogue_context = first_encounter.get("context", f"first_meeting_{mentor_id}")
                else:
                    # Fallback to regular introduction
                    introduction = self.narrative_content.get_introduction(mentor_id)
                    if introduction:
                        dialogue_context = introduction.get("context", f"first_meeting_{mentor_id}")
            else:
                # Regular first meeting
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
        
        # Fetch region and world state context
        region_context = None
        world_state_context = None
        
        if self.region_service and session.current_region_id:
            region_state = await self.region_service.get_region_state(
                session_id, session.current_region_id
            )
            if region_state:
                region_context = {
                    "region_id": session.current_region_id,
                    "location_id": None,  # Could be enhanced to track current location
                    "region_state": region_state.region_state or {},
                    "visual_changes": region_state.visual_changes or []
                }
        
        if self.world_state_service:
            world_state = await self.world_state_service.get_world_state(session_id)
            if world_state:
                world_state_context = {
                    "global_state": world_state.global_state or {}
                }
        
        # Generate initial dialogue with relationship-aware context
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input="",  # Initial greeting
            context=dialogue_context,
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context,
            region_context=region_context,
            world_state_context=world_state_context
        )
        
        # Apply lens filtering to options if lens service is available
        if hasattr(self, 'lens_service') and self.lens_service:
            active_lens = await self.lens_service.get_active_lens(UUID(session_id))
            response["options"] = self.lens_service.apply_lens_to_dialogue_options(
                response.get("options", []),
                active_lens
            )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=response["mentor_message"],
            player_input="",
            input_type="none",
            interaction_type=None,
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
        choice_id: Optional[str] = None,
        reasoning_text: Optional[str] = None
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
        
        # Initialize deltas with base values (will be updated after relationship update)
        understanding_delta = base_understanding_delta
        trust_delta = base_trust_delta
        impact_delta = base_impact_delta
        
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
        
        # Calculate actual deltas (the change that occurred)
        if relationship:
            understanding_delta = relationship.understanding_level - previous_understanding
            trust_delta = relationship.trust_level - previous_trust
            impact_delta = relationship.impact_level - previous_impact
        
        # Check for relationship level progression
        new_level = relationship.relationship_level if relationship else 1
        level_changed = new_level > previous_level
        progression_moment = None
        if level_changed:
            progression_moment = self.narrative_content.get_progression_moment(
                mentor_id, previous_level, new_level
            )
        
        # Check for journey choice moment (Act I)
        act1_state = game_state.get("act1", {})
        journey_choice_data = None
        if (act1_state.get("disruption_triggered", False) and 
            not act1_state.get("journey_begun", False) and
            relationship and relationship.relationship_level >= 1):
            # Check if journey choice should be triggered
            dialogue_count = len(await self.dialogue_repo.get_history(UUID(session_id)))
            journey_choice_data = self.narrative_content.get_journey_choice_data()
            if journey_choice_data:
                trigger_conditions = journey_choice_data.get("trigger_conditions", {})
                min_exchanges = trigger_conditions.get("min_dialogue_exchanges", 3)
                if dialogue_count >= min_exchanges:
                    # Journey choice should be presented
                    journey_choice_data["should_trigger"] = True
        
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
        
        # Fetch region and world state context
        region_context = None
        world_state_context = None
        
        if self.region_service and session.current_region_id:
            region_state = await self.region_service.get_region_state(
                session_id, session.current_region_id
            )
            if region_state:
                region_context = {
                    "region_id": session.current_region_id,
                    "location_id": None,  # Could be enhanced to track current location
                    "region_state": region_state.region_state or {},
                    "visual_changes": region_state.visual_changes or []
                }
        
        if self.world_state_service:
            world_state = await self.world_state_service.get_world_state(session_id)
            if world_state:
                world_state_context = {
                    "global_state": world_state.global_state or {}
                }
        
        # Build investigation context if investigation service is available
        investigation_context = None
        if self.investigation_service:
            # Check if player has active investigations related to current dialogue topic
            discovered = await self.investigation_service.get_discovered_investigations(
                UUID(session_id),
                completed=False
            )
            if discovered:
                # Get current stage data for active investigations
                active_investigations = [
                    inv for inv in discovered
                    if inv.get("current_stage_data") and not inv.get("completed_at")
                ]
                if active_investigations:
                    investigation_context = {
                        "active_investigations": [
                            {
                                "investigation_id": inv.get("investigation_id"),
                                "title": inv.get("title"),
                                "category": inv.get("category"),
                                "current_stage": inv.get("current_stage"),
                                "current_stage_data": inv.get("current_stage_data")
                            }
                            for inv in active_investigations[:3]  # Limit to 3 most relevant
                        ]
                    }
        
        # Generate response with relationship context
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input=player_input,
            context=dialogue_context,
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context,
            region_context=region_context,
            world_state_context=world_state_context,
            investigation_context=investigation_context
        )
        
        # Apply lens filtering to options if lens service is available
        if hasattr(self, 'lens_service') and self.lens_service:
            active_lens = await self.lens_service.get_active_lens(UUID(session_id))
            response["options"] = self.lens_service.apply_lens_to_dialogue_options(
                response.get("options", []),
                active_lens
            )
        
        # Use current_sequence (the sequence we're responding to) and increment for the response
        # If sequence_number was provided and different, we still use current_sequence
        next_sequence = current_sequence + 1
        
        # Calculate and apply consequences if consequence service is available
        consequences_applied = []
        if self.consequence_service:
            choice_context = {
                "choice_id": choice_id or f"choice_{next_sequence}",
                "choice_text": player_input,
                "region_id": session.current_region_id,
                "mentor_id": mentor_id
            }
            consequences = await self.consequence_service.calculate_consequences(
                session_id, 
                choice_context["choice_id"],
                player_input,
                choice_context
            )
            if consequences:
                result = await self.consequence_service.apply_consequences(session_id, consequences)
                consequences_applied = result.get("applied", [])
        
        # Analyze reasoning if provided
        reasoning_analysis = None
        if reasoning_text and self.reasoning_service:
            try:
                reasoning_analysis = await self.reasoning_service.analyze_reasoning(
                    session_id=UUID(session_id),
                    reasoning_text=reasoning_text,
                    choice_id=choice_id or f"choice_{next_sequence}",
                    choice_text=player_input
                )
            except Exception as e:
                # Log error but don't fail the dialogue response
                print(f"Error analyzing reasoning: {e}")
        
        # Save choice log
        # We need to get the session from one of the repos - they all share the same session
        from app.database.repositories.choice_repo import ChoiceRepository
        choice_repo = ChoiceRepository(self.session_repo.session)
        final_choice_id = choice_id or f"choice_{next_sequence}"
        await choice_repo.create(
            session_id=UUID(session_id),
            choice_id=final_choice_id,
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
                "pattern_detected": impact_analysis["pattern_detected"],
                "consequences_applied": [c.get("id") for c in consequences_applied] if consequences_applied else [],
                "reasoning_analysis": reasoning_analysis
            }
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=response["mentor_message"],
            player_input=player_input,
            input_type=input_type,
            interaction_type=None,  # Regular dialogue response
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
        
        # Phase 4 Integration: Auto-generate journal entries and trigger reflection prompts
        journal_entry_created = None
        reflection_prompt_created = None
        
        if self.journal_service:
            # Auto-generate journal entry for significant moments
            should_create_journal = (
                level_changed or  # Relationship level progression
                beat_completed or  # Questline beat completion
                (understanding_delta >= 5) or  # Significant understanding increase
                (abs(base_understanding_delta) >= 5)  # Large understanding change
            )
            
            if should_create_journal:
                try:
                    journal_entry_created = await self.journal_service.generate_auto_entry(
                        session_id=UUID(session_id),
                        trigger="dialogue_moment",
                        context={
                            "mentor_id": mentor_id,
                            "player_input": player_input,
                            "mentor_message": response["mentor_message"],
                            "relationship_level": relationship.relationship_level,
                            "understanding_delta": base_understanding_delta,
                            "trust_delta": base_trust_delta,
                            "level_changed": level_changed,
                            "beat_completed": beat_completed,
                            "sequence_number": next_sequence
                        }
                    )
                except Exception as e:
                    # Log error but don't fail the dialogue response
                    print(f"Error generating journal entry: {e}")
            
            # Trigger reflection prompts at key moments
            should_trigger_reflection = (
                level_changed or  # Relationship level progression
                (relationship.relationship_level >= 3 and next_sequence % 5 == 0) or  # Periodic prompts at high levels
                beat_completed  # Questline beat completion
            )
            
            if should_trigger_reflection:
                try:
                    # Get reflection prompt text based on context
                    prompt_text = self._generate_reflection_prompt_text(
                        mentor_id=mentor_id,
                        context={
                            "level_changed": level_changed,
                            "new_level": relationship.relationship_level,
                            "beat_completed": beat_completed,
                            "mentor_message": response["mentor_message"]
                        }
                    )
                    
                    if prompt_text:
                        reflection_prompt_created = await self.journal_service.create_reflection_prompt(
                            session_id=UUID(session_id),
                            prompt_text=prompt_text,
                            journal_entry_id=UUID(journal_entry_created["id"]) if journal_entry_created else None
                        )
                except Exception as e:
                    # Log error but don't fail the dialogue response
                    print(f"Error creating reflection prompt: {e}")
        
        # Build world state update response
        world_state_update = None
        if consequences_applied:
            world_state_update = {
                "consequences_applied": [
                    {
                        "id": c.get("id"),
                        "type": c.get("type"),
                        "region_id": c.get("effects", [{}])[0].get("region_id") if c.get("effects") else None,
                        "changes": c.get("effects", [{}])[0].get("changes") if c.get("effects") else {}
                    }
                    for c in consequences_applied
                ]
            }
        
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
            "world_state_update": world_state_update,
            "reasoning_analysis": reasoning_analysis,
            "journal_entry_created": journal_entry_created,
            "reflection_prompt_created": reflection_prompt_created,
            "journey_choice": journey_choice_data if journey_choice_data and journey_choice_data.get("should_trigger") else None,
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
    
    def _generate_reflection_prompt_text(
        self,
        mentor_id: str,
        context: Dict[str, Any]
    ) -> Optional[str]:
        """Generate reflection prompt text based on context"""
        if context.get("level_changed"):
            new_level = context.get("new_level", 1)
            return f"Your relationship with {mentor_id} has deepened to level {new_level}. How does this progression reflect your understanding of their teachings?"
        
        if context.get("beat_completed"):
            return f"After this exchange with {mentor_id}, what insights have you gained about your philosophical journey?"
        
        # Default prompt for periodic reflections
        return f"Reflect on your recent conversation with {mentor_id}. What questions or thoughts does it raise for you?"
    
    async def parse_player_intent(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str
    ) -> dict:
        """Parse player input to detect interaction intent"""
        # Load conversation history
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id, limit=5)
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in history
        ]
        
        # Parse intent using LLM service
        intent_result = await self.llm_service.parse_interaction_intent(
            player_input=player_input,
            mentor_id=mentor_id,
            conversation_history=conversation_history
        )
        
        return intent_result
    
    async def explain_concept(
        self,
        session_id: str,
        mentor_id: str,
        concept: str,
        complexity_level: Optional[str] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Generate a concept explanation at appropriate complexity"""
        # Get relationship and understanding
        relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        understanding = relationship.understanding_level if relationship else 0
        rel_level = relationship.relationship_level if relationship else 1
        
        # Get previously explained concepts
        session = await self.session_repo.get_by_id(UUID(session_id))
        game_state = session.game_state or {}
        explained_concepts = game_state.get("explained_concepts", {}).get(mentor_id, [])
        
        # Get conversation history for context
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id, limit=5)
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in history
        ]
        
        # Generate explanation
        explanation = await self.llm_service.explain_concept(
            mentor_id=mentor_id,
            concept=concept,
            understanding_level=understanding,
            relationship_level=rel_level,
            complexity_level=complexity_level,
            conversation_history=conversation_history,
            previously_explained=explained_concepts
        )
        
        # Update understanding if explanation was helpful
        if explanation.get("understanding_boost"):
            await self.relationship_service.update_relationship(
                session_id=UUID(session_id),
                mentor_id=mentor_id,
                understanding_delta=explanation["understanding_boost"],
                trust_delta=1,
                impact_delta=0,
                trigger="concept_explanation"
            )
        
        # Track explained concept
        if "explained_concepts" not in game_state:
            game_state["explained_concepts"] = {}
        if mentor_id not in game_state["explained_concepts"]:
            game_state["explained_concepts"][mentor_id] = []
        
        concept_entry = f"{concept}:{explanation['complexity_level']}"
        if concept_entry not in game_state["explained_concepts"][mentor_id]:
            game_state["explained_concepts"][mentor_id].append(concept_entry)
        
        await self.session_repo.update(UUID(session_id), {"game_state": game_state})
        
        # Save to dialogue log
        next_sequence = sequence_number + 1 if sequence_number else await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id) + 1
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=explanation["explanation"],
            player_input=f"Can you explain {concept}?",
            input_type="concept_request",
            interaction_type="explain_concept",
            sequence_number=next_sequence,
            llm_metadata={"concept": concept, "complexity": explanation["complexity_level"]}
        )
        
        return {
            "explanation": explanation["explanation"],
            "complexity_level": explanation["complexity_level"],
            "follow_up_questions": explanation["follow_up_questions"],
            "related_concepts": explanation["related_concepts"],
            "understanding_boost": explanation["understanding_boost"],
            "sequence_number": next_sequence
        }
    
    async def initiate_interaction(
        self,
        session_id: str,
        mentor_id: str,
        interaction_type: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Route proactive interaction to appropriate handler"""
        # Validate interaction type
        valid_types = [
            "ask_question", "request_teaching", "share_experience", "challenge",
            "request_story", "request_practice", "compare_perspectives",
            "request_clarification", "express_doubt", "request_reflection_time",
            "change_subject", "request_observe", "request_help",
            "express_gratitude", "request_meet_later", "explain_concept"
        ]
        
        if interaction_type not in valid_types:
            raise ValueError(f"Invalid interaction type: {interaction_type}")
        
        # Route to specific handler
        handler_map = {
            "ask_question": self.handle_ask_question,
            "request_teaching": self.handle_request_teaching,
            "share_experience": self.handle_share_experience,
            "challenge": self.handle_challenge,
            "request_story": self.handle_request_story,
            "request_practice": self.handle_request_practice,
            "compare_perspectives": self.handle_compare_perspectives,
            "request_clarification": self.handle_request_clarification,
            "express_doubt": self.handle_express_doubt,
            "request_reflection_time": self.handle_request_reflection_time,
            "change_subject": self.handle_change_subject,
            "request_observe": self.handle_request_observe,
            "request_help": self.handle_request_help,
            "express_gratitude": self.handle_express_gratitude,
            "request_meet_later": self.handle_request_meet_later,
            "explain_concept": self.handle_explain_concept
        }
        
        handler = handler_map.get(interaction_type)
        if not handler:
            raise ValueError(f"No handler for interaction type: {interaction_type}")
        
        return await handler(session_id, mentor_id, player_input, extracted_data, sequence_number)
    
    async def _handle_interaction_base(
        self,
        session_id: str,
        mentor_id: str,
        interaction_type: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None,
        relationship_deltas: Optional[Dict[str, int]] = None
    ) -> dict:
        """Base handler for all interactions"""
        # Get relationship context
        relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        relationship_level = relationship.relationship_level if relationship else 1
        understanding = relationship.understanding_level if relationship else 0
        trust = relationship.trust_level if relationship else 0
        
        # Get conversation history
        history = await self.dialogue_repo.get_history(UUID(session_id), mentor_id, limit=5)
        conversation_history = [
            {
                "mentor_message": log.mentor_message,
                "player_input": log.player_input,
                "sequence": log.sequence_number
            }
            for log in history
        ]
        
        # Build cross-mentor context for Level 3+ relationships
        cross_mentor_context = {}
        if relationship and relationship.relationship_level >= 3:
            cross_mentor_context = await self._build_cross_mentor_context(
                UUID(session_id), mentor_id
            )
        
        # Generate response
        response = await self.llm_service.generate_interaction_response(
            mentor_id=mentor_id,
            interaction_type=interaction_type,
            player_input=player_input,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            conversation_history=conversation_history,
            extracted_data=extracted_data,
            cross_mentor_context=cross_mentor_context
        )
        
        # Update relationship if deltas provided
        if relationship_deltas:
            await self.relationship_service.update_relationship(
                session_id=UUID(session_id),
                mentor_id=mentor_id,
                understanding_delta=relationship_deltas.get("understanding", 0),
                trust_delta=relationship_deltas.get("trust", 0),
                impact_delta=relationship_deltas.get("impact", 0),
                trigger=f"interaction_{interaction_type}"
            )
        
        # Get next sequence
        next_sequence = sequence_number + 1 if sequence_number else await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id) + 1
        
        # Save to dialogue log
        await self.dialogue_repo.save_message(
            session_id=UUID(session_id),
            mentor_id=mentor_id,
            mentor_message=response["mentor_message"],
            player_input=player_input,
            input_type="proactive",
            interaction_type=interaction_type,
            sequence_number=next_sequence,
            llm_metadata={"interaction_type": interaction_type, "extracted_data": extracted_data}
        )
        
        # Track interaction in game_state
        session = await self.session_repo.get_by_id(UUID(session_id))
        game_state = session.game_state or {}
        if "interaction_history" not in game_state:
            game_state["interaction_history"] = {}
        if mentor_id not in game_state["interaction_history"]:
            game_state["interaction_history"][mentor_id] = []
        
        game_state["interaction_history"][mentor_id].append({
            "interaction_type": interaction_type,
            "timestamp": datetime.utcnow().isoformat(),
            "context": player_input[:100]
        })
        
        await self.session_repo.update(UUID(session_id), {"game_state": game_state})
        
        # Format options
        formatted_options = self._format_options(response.get("options", []))
        
        # Get updated relationship
        updated_relationship = await self.relationship_service.get_relationship(
            UUID(session_id), mentor_id
        )
        
        return {
            "dialogue_id": str(UUID(session_id)),
            "mentor_message": response["mentor_message"],
            "options": formatted_options,
            "sequence_number": next_sequence,
            "interaction_type": interaction_type,
            "relationship_context": {
                "mentor_id": mentor_id,
                "relationship_level": updated_relationship.relationship_level if updated_relationship else 1,
                "understanding": updated_relationship.understanding_level if updated_relationship else 0,
                "trust": updated_relationship.trust_level if updated_relationship else 0,
                "impact": updated_relationship.impact_level if updated_relationship else 0
            },
            "metadata": {"interaction_type": interaction_type}
        }
    
    def _format_options(self, options: List[Dict]) -> List[Dict]:
        """Format options for response"""
        formatted = []
        for i, opt in enumerate(options[:4]):
            formatted.append({
                "id": f"opt_{i+1}",
                "type": "guided",
                "text": opt.get("text", ""),
                "description": opt.get("description", "")
            })
        return formatted
    
    # Individual interaction handlers
    async def handle_ask_question(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player asking their own question"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "ask_question", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": 1, "impact": 1}
        )
    
    async def handle_request_teaching(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting teaching on a topic"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_teaching", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 3, "trust": 2, "impact": 2}
        )
    
    async def handle_share_experience(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player sharing personal experience"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "share_experience", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 1, "trust": 3, "impact": 2}
        )
    
    async def handle_challenge(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player challenging mentor's view"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "challenge", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": -1, "impact": 3}
        )
    
    async def handle_request_story(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting a story or example"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_story", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": 1, "impact": 1}
        )
    
    async def handle_request_practice(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting practice or exercise"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_practice", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 3, "trust": 2, "impact": 2}
        )
    
    async def handle_compare_perspectives(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player comparing perspectives with other mentors"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "compare_perspectives", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 4, "trust": 1, "impact": 3}
        )
    
    async def handle_request_clarification(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting clarification"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_clarification", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": 1, "impact": 1}
        )
    
    async def handle_express_doubt(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player expressing doubt or confusion"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "express_doubt", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 1, "trust": 2, "impact": 1}
        )
    
    async def handle_request_reflection_time(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting reflection time"""
        # Special handling: pause conversation
        session = await self.session_repo.get_by_id(UUID(session_id))
        game_state = session.game_state or {}
        
        current_sequence = await self.dialogue_repo.get_latest_sequence(UUID(session_id), mentor_id)
        
        if "conversation_pauses" not in game_state:
            game_state["conversation_pauses"] = {}
        
        game_state["conversation_pauses"][mentor_id] = {
            "paused_at_sequence": current_sequence,
            "pause_reason": "requested_reflection",
            "resumable": True
        }
        
        await self.session_repo.update(UUID(session_id), {"game_state": game_state})
        
        # Generate response acknowledging pause
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_reflection_time", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 0, "trust": 1, "impact": 0}
        )
    
    async def handle_change_subject(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player changing the subject"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "change_subject", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 0, "trust": 0, "impact": 0}
        )
    
    async def handle_request_observe(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting to observe mentor"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_observe", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": 2, "impact": 1}
        )
    
    async def handle_request_help(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting help with a problem"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_help", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 2, "trust": 3, "impact": 2}
        )
    
    async def handle_express_gratitude(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player expressing gratitude"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "express_gratitude", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 0, "trust": 2, "impact": 1}
        )
    
    async def handle_request_meet_later(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting to meet again later"""
        return await self._handle_interaction_base(
            session_id, mentor_id, "request_meet_later", player_input,
            extracted_data, sequence_number,
            relationship_deltas={"understanding": 0, "trust": 1, "impact": 0}
        )
    
    async def handle_explain_concept(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        sequence_number: Optional[int] = None
    ) -> dict:
        """Handle player requesting concept explanation"""
        # Extract concept from player input or extracted_data
        concept = extracted_data.get("concept", "") if extracted_data else ""
        if not concept:
            # Try to extract from player input
            import re
            match = re.search(r'explain\s+([^?\.]+)', player_input.lower())
            if match:
                concept = match.group(1).strip()
        
        if not concept:
            raise ValueError("No concept specified for explanation")
        
        # Get complexity level if specified
        complexity_level = extracted_data.get("complexity_level") if extracted_data else None
        
        # Use explain_concept method
        explanation_result = await self.explain_concept(
            session_id=session_id,
            mentor_id=mentor_id,
            concept=concept,
            complexity_level=complexity_level,
            sequence_number=sequence_number
        )
        
        # Format as dialogue response
        return {
            "dialogue_id": session_id,
            "mentor_message": explanation_result["explanation"],
            "options": [
                {"id": f"q_{i}", "type": "guided", "text": q, "description": "Follow-up question"}
                for i, q in enumerate(explanation_result["follow_up_questions"][:3])
            ],
            "sequence_number": explanation_result["sequence_number"],
            "interaction_type": "explain_concept",
            "metadata": {
                "concept": concept,
                "complexity_level": explanation_result["complexity_level"],
                "related_concepts": explanation_result["related_concepts"]
            }
        }

