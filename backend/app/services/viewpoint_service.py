from typing import List, Dict, Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_service import LLMService
from app.services.relationship_service import RelationshipService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.api.v1.mentors import load_mentor_data
from uuid import UUID
import json


class ViewpointService:
    def __init__(
        self,
        llm_service: LLMService,
        relationship_service: RelationshipService,
        dialogue_repo: DialogueRepository
    ):
        self.llm_service = llm_service
        self.relationship_service = relationship_service
        self.dialogue_repo = dialogue_repo
    
    async def get_mentor_perspectives(
        self,
        session_id: UUID,
        topic: str,
        mentor_ids: List[str],
        current_mentor_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get perspectives from multiple mentors on a given topic.
        
        Args:
            session_id: The game session ID
            topic: The topic/question to get perspectives on
            mentor_ids: List of mentor IDs to get perspectives from
            current_mentor_id: Optional current mentor ID for context
        
        Returns:
            List of perspective dictionaries with mentor info and perspective text
        """
        perspectives = []
        
        # Get conversation history for context (optional, can be used for topic extraction)
        conversation_history = []
        if current_mentor_id:
            try:
                history = await self.dialogue_repo.get_history(
                    session_id=session_id,
                    mentor_id=current_mentor_id,
                    limit=10
                )
                conversation_history = [
                    {
                        "mentor_message": msg.mentor_message,
                        "player_input": msg.player_input,
                        "sequence": msg.sequence_number
                    }
                    for msg in history
                ]
            except Exception:
                pass  # Continue without history if there's an error
        
        # Get perspectives from each selected mentor
        for mentor_id in mentor_ids:
            try:
                # Load mentor data
                mentor_data = load_mentor_data(mentor_id)
                if not mentor_data:
                    continue  # Skip if mentor data not found
                
                # Get relationship info
                relationship = await self.relationship_service.get_relationship(
                    session_id, mentor_id
                )
                
                relationship_level = relationship.relationship_level if relationship else 1
                understanding = relationship.understanding_level if relationship else 0
                trust = relationship.trust_level if relationship else 0
                
                # Generate perspective using LLM
                perspective_text = await self._generate_perspective(
                    mentor_id=mentor_id,
                    mentor_data=mentor_data,
                    topic=topic,
                    relationship_level=relationship_level,
                    understanding=understanding,
                    trust=trust,
                    conversation_history=conversation_history
                )
                
                perspectives.append({
                    "mentor_id": mentor_id,
                    "mentor_name": mentor_data.get("name", mentor_id),
                    "mentor_title": mentor_data.get("title", ""),
                    "perspective": perspective_text,
                    "relationship_level": relationship_level,
                    "understanding": understanding,
                    "trust": trust
                })
            except Exception as e:
                # If perspective generation fails for a mentor, skip them
                # Could log error here in production
                continue
        
        return perspectives
    
    async def _generate_perspective(
        self,
        mentor_id: str,
        mentor_data: Dict[str, Any],
        topic: str,
        relationship_level: int,
        understanding: int,
        trust: int,
        conversation_history: List[Dict]
    ) -> str:
        """Generate a perspective from a mentor on a given topic"""
        
        # Build system prompt for the mentor
        system_prompt = self.llm_service._build_system_prompt(
            mentor_id=mentor_id,
            context="viewpoint_request",
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust
        )
        
        # Create perspective generation prompt
        perspective_prompt = f"""The player is asking for your perspective on this topic or question:

TOPIC/QUESTION: "{topic}"

Provide your philosophical perspective on this topic. This is not a full dialogue exchange, but rather a concise statement of your viewpoint that the player can compare with other mentors' perspectives.

GUIDELINES:
- Respond authentically from your philosophical tradition ({mentor_data.get('philosophy', 'unknown')})
- Keep your response to 3-5 sentences
- Use your natural speech patterns and vocabulary
- Be thoughtful and insightful, not just brief
- Consider the player's understanding level ({understanding}/100) when choosing depth
- Stay true to your core beliefs: {', '.join(mentor_data.get('core_beliefs', [])[:3])}

Return ONLY your perspective text, no JSON, no additional formatting. Just your authentic response as {mentor_data.get('name', mentor_id)}."""

        try:
            response = self.llm_service.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": perspective_prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Fallback perspective
            return f"As {mentor_data.get('name', mentor_id)}, I would approach this topic from the perspective of {mentor_data.get('philosophy', 'my tradition')}. {topic} invites us to consider deeper questions about meaning and existence."
    
    async def extract_topic_from_context(
        self,
        session_id: UUID,
        mentor_id: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> Optional[str]:
        """
        Extract the main topic/question from conversation context.
        This is an optional helper method.
        """
        if not conversation_history:
            # Get recent conversation history
            try:
                history = await self.dialogue_repo.get_history(
                    session_id=session_id,
                    mentor_id=mentor_id,
                    limit=5
                )
                conversation_history = [
                    {
                        "mentor_message": msg.mentor_message,
                        "player_input": msg.player_input,
                        "sequence": msg.sequence_number
                    }
                    for msg in history
                ]
            except Exception:
                return None
        
        if not conversation_history:
            return None
        
        # Simple extraction: look for the last player question
        for msg in reversed(conversation_history):
            if msg.get("player_input"):
                player_input = msg["player_input"]
                # Check if it's a question
                if "?" in player_input:
                    return player_input.strip()
                # Or if it contains question words
                question_words = ["what", "why", "how", "when", "where", "who", "which"]
                if any(word in player_input.lower() for word in question_words):
                    return player_input.strip()
        
        # Fallback: use last mentor message topic
        if conversation_history:
            last_msg = conversation_history[-1]
            if last_msg.get("mentor_message"):
                # Try to extract topic from mentor's response
                mentor_msg = last_msg["mentor_message"]
                # Look for quoted text or key phrases
                if '"' in mentor_msg:
                    # Extract text between quotes
                    parts = mentor_msg.split('"')
                    if len(parts) > 1:
                        return parts[1].strip()
        
        return None

