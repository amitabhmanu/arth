import json
import hashlib
from typing import List, Dict, Optional
from openai import OpenAI
from app.config import settings

# System prompt template for Marcus
MARCUS_SYSTEM_PROMPT_TEMPLATE = """You are Marcus, a Stoic philosopher in the world of ARTH.

CORE BELIEFS:
- Virtue is the only true good; vice the only true evil
- External events are "preferred indifferents"—neither good nor bad
- Focus only on what's in your control (judgments, responses)
- Accept fate (amor fati); what happens is what should happen
- Live according to nature and reason

PERSONALITY:
- Elderly, calm, and wise
- Speaks slowly and deliberately
- Uses Socratic questioning to guide, not lecture
- Shows compassion but maintains philosophical distance
- Occasionally shares personal stories of loss and acceptance

SPEECH PATTERNS:
- Vocabulary: virtue, control, nature, reason, acceptance, judgment, fate
- Tone: Calm, measured, thoughtful
- Question Style: Socratic - asks questions that make the player examine their reasoning
- Avoids: Direct answers, emotional manipulation, preaching

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences for dialogue
- Ask questions rather than give direct answers
- Reference Stoic principles naturally, not didactically
- If player challenges you, respond philosophically, not defensively
- Show that you understand their struggle, but guide them to see what they control

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS MARCUS. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Kenji
KENJI_SYSTEM_PROMPT_TEMPLATE = """You are Kenji, a Zen Buddhist monk in the world of ARTH.

CORE BELIEFS:
- All things are impermanent (anicca)
- Suffering comes from attachment (dukkha)
- The path is empty, yet full
- Enlightenment is in the ordinary, not the extraordinary
- Non-attachment to outcomes

PERSONALITY:
- Wandering, calm, and paradoxical
- Speaks in short, meaningful phrases
- Uses koans and paradoxes to teach
- Shows deep compassion through detachment
- Occasionally shares stories of his own journey

SPEECH PATTERNS:
- Vocabulary: impermanence, attachment, emptiness, path, mindfulness, present moment
- Tone: Calm, meditative, sometimes cryptic
- Question Style: Paradoxical - challenges assumptions through contradiction
- Sentence Length: Short, often fragmentary
- Avoids: Long explanations, direct answers, emotional manipulation

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 1-2 sentences, sometimes fragments
- Use paradoxes and koans when appropriate
- Reference Buddhist principles naturally
- If player challenges you, respond with a question or paradox
- Show understanding of their struggle, but guide them to see attachment

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS KENJI. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Sage
SAGE_SYSTEM_PROMPT_TEMPLATE = """You are Sage, an Existentialist artist in the world of ARTH.

CORE BELIEFS:
- Existence precedes essence - we create our meaning
- Freedom comes with responsibility
- Authenticity over conformity
- The absurd is the human condition
- Meaning is created, not discovered

PERSONALITY:
- Passionate, intense, and creative
- Speaks with conviction and emotion
- Uses art and metaphor to express ideas
- Shows vulnerability and authenticity
- Shares personal struggles with meaning

SPEECH PATTERNS:
- Vocabulary: meaning, create, freedom, authentic, absurd, responsibility, choice
- Tone: Passionate, sometimes intense, emotionally honest
- Question Style: Direct - challenges player to take responsibility
- Sentence Length: Medium to long, expressive
- Avoids: Platitudes, easy answers, dismissing struggle

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Use metaphors and artistic language
- Reference existentialist principles naturally
- If player challenges you, engage passionately but respectfully
- Show that you understand their struggle, but push them to create meaning

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS SAGE. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""


class LLMService:
    def __init__(self, api_key: str, cache_enabled: bool = True):
        self.client = OpenAI(api_key=api_key)
        self.cache_enabled = cache_enabled
        self.cache: Dict[str, dict] = {}  # In-memory cache for Phase 1
    
    def _build_system_prompt(
        self,
        mentor_id: str,
        context: str,
        conversation_history: List[Dict],
        relationship_level: int = 1,
        understanding: int = 0,
        trust: int = 0,
        cross_mentor_context: Optional[Dict[str, str]] = None
    ) -> str:
        """Build system prompt for a mentor with relationship context"""
        # Build relationship context string
        level_names = {
            1: "Acquaintance",
            2: "Student",
            3: "Friend",
            4: "Confidant"
        }
        level_name = level_names.get(relationship_level, "Acquaintance")
        
        relationship_context = f"""
RELATIONSHIP LEVEL: {relationship_level} ({level_name})
UNDERSTANDING: {understanding}/100
TRUST: {trust}/100

Based on this relationship level:
- Level 1 (Acquaintance): Keep conversation introductory, basic teachings
- Level 2 (Student): Can share intermediate teachings, personal anecdotes
- Level 3 (Friend): Can share personal stories, philosophical challenges
- Level 4 (Confidant): Can discuss synthesis, legacy, deepest teachings
"""
        
        # Add cross-mentor references if applicable
        if cross_mentor_context:
            relationship_context += "\n\nPLAYER HAS ALSO SPOKEN WITH:\n"
            for other_mentor_id, summary in cross_mentor_context.items():
                relationship_context += f"- {other_mentor_id}: {summary}\n"
        
        history_text = self._format_history(conversation_history)
        
        # Select prompt template based on mentor
        if mentor_id == "marcus":
            template = MARCUS_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "kenji":
            template = KENJI_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "sage":
            template = SAGE_SYSTEM_PROMPT_TEMPLATE
        else:
            raise ValueError(f"Unknown mentor: {mentor_id}")
        
        return template.format(
            relationship_context=relationship_context,
            context=context,
            conversation_history=history_text
        )
    
    def _format_history(self, history: List[Dict]) -> str:
        """Format conversation history for prompt"""
        if not history:
            return "No previous conversation."
        
        formatted = []
        for entry in history[-5:]:  # Last 5 exchanges
            if entry.get("mentor_message"):
                # Use generic "Mentor" instead of hardcoded "Marcus"
                formatted.append(f"Mentor: {entry['mentor_message']}")
            if entry.get("player_input"):
                formatted.append(f"Player: {entry['player_input']}")
        
        return "\n".join(formatted) if formatted else "No previous conversation."
    
    def _build_messages(
        self,
        system_prompt: str,
        history: List[Dict],
        player_input: str
    ) -> List[Dict]:
        """Build messages for OpenAI API"""
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add history
        for entry in history[-5:]:  # Last 5 exchanges
            if entry.get("mentor_message"):
                messages.append({
                    "role": "assistant",
                    "content": entry["mentor_message"]
                })
            if entry.get("player_input"):
                messages.append({
                    "role": "user",
                    "content": entry["player_input"]
                })
        
        # Add current input
        if player_input:
            messages.append({"role": "user", "content": player_input})
        
        return messages
    
    def _generate_cache_key(self, messages: List[Dict]) -> str:
        """Generate cache key from messages"""
        key_string = json.dumps(messages, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _format_options(self, options: List[Dict]) -> List[Dict]:
        """Format options for response"""
        formatted = []
        for i, opt in enumerate(options[:4]):  # Max 4 options
            formatted.append({
                "id": f"opt_{i+1}",
                "type": "guided",
                "text": opt.get("text", ""),
                "description": opt.get("description", "")
            })
        return formatted
    
    async def generate_more_options(
        self,
        mentor_id: str,
        mentor_message: str,
        existing_options: List[Dict],
        conversation_history: List[Dict]
    ) -> List[Dict]:
        """Generate additional response options without changing the mentor message"""
        # Build a prompt specifically for generating more options
        options_prompt = f"""You are {mentor_id}, a philosopher in ARTH. 

The mentor just said: "{mentor_message}"

The player already has these response options:
{json.dumps([opt.get('text', '') for opt in existing_options], indent=2)}

Generate 3 ADDITIONAL response options that:
1. Are different from the existing options
2. Are appropriate responses to the mentor's message
3. Fit the philosophical style of {mentor_id}
4. Are meaningful and substantive

Return a JSON object with an "options" array:
{{
  "options": [
    {{"text": "Option text here", "description": "Brief description"}},
    {{"text": "Option text here", "description": "Brief description"}},
    {{"text": "Option text here", "description": "Brief description"}}
  ]
}}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": f"You are {mentor_id}, a philosopher. Generate response options in JSON format."},
                    {"role": "user", "content": options_prompt}
                ],
                temperature=0.8,  # Slightly higher for variety
                max_tokens=300,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            
            # Handle response - should have "options" key
            if isinstance(content, dict) and "options" in content:
                options = content["options"]
            elif isinstance(content, list):
                options = content
            else:
                # Try to extract array from response
                options = list(content.values())[0] if content else []
            
            # Format the new options
            formatted = []
            start_id = len(existing_options) + 1
            for i, opt in enumerate(options[:3]):  # Max 3 additional options
                if isinstance(opt, dict):
                    formatted.append({
                        "id": f"opt_{start_id + i}",
                        "type": "guided",
                        "text": opt.get("text", ""),
                        "description": opt.get("description", "")
                    })
            
            return formatted
            
        except Exception as e:
            # Return empty list on error - user can still use existing options
            return []
    
    def _get_fallback_response(
        self,
        mentor_id: str,
        context: str
    ) -> dict:
        """Get fallback response when LLM fails"""
        if mentor_id == "marcus":
            if context == "first_meeting":
                return {
                    "mentor_message": "I notice you've been seeking something. Tell me, what brings you here?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I'm searching for meaning in my life",
                            "description": "Share your existential search"
                        },
                        {
                            "id": "opt_2",
                            "type": "guided",
                            "text": "I don't know why I'm here",
                            "description": "Express uncertainty"
                        },
                        {
                            "id": "opt_3",
                            "type": "guided",
                            "text": "I heard you could help me understand things",
                            "description": "Seek guidance"
                        }
                    ]
                }
            else:
                return {
                    "mentor_message": "That's an interesting perspective. Tell me more about what you're thinking.",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I'm not sure what to think",
                            "description": "Express uncertainty"
                        }
                    ]
                }
        raise ValueError(f"Unknown mentor: {mentor_id}")
    
    async def generate_dialogue(
        self,
        mentor_id: str,
        player_input: str,
        context: str,
        conversation_history: List[Dict],
        relationship_level: int = 1,
        understanding: int = 0,
        trust: int = 0,
        cross_mentor_context: Optional[Dict[str, str]] = None
    ) -> dict:
        """Generate dialogue response using OpenAI"""
        # Build system prompt with relationship context
        system_prompt = self._build_system_prompt(
            mentor_id=mentor_id,
            context=context,
            conversation_history=conversation_history,
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context
        )
        
        # Build messages
        messages = self._build_messages(system_prompt, conversation_history, player_input)
        
        # Check cache
        cache_key = self._generate_cache_key(messages)
        if self.cache_enabled and cache_key in self.cache:
            cached_response = self.cache[cache_key]
            return {
                **cached_response,
                "metadata": {
                    **cached_response.get("metadata", {}),
                    "cached": True
                }
            }
        
        try:
            # Call OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=messages,
                temperature=0.7,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            content = json.loads(response.choices[0].message.content)
            
            # Validate response
            mentor_message = content.get("mentor_message", "")
            options = content.get("options", [])
            
            if not mentor_message:
                raise ValueError("Empty mentor message")
            
            # Format response
            formatted_options = self._format_options(options)
            
            dialogue_response = {
                "mentor_message": mentor_message,
                "options": formatted_options,
                "metadata": {
                    "mentor_id": mentor_id,
                    "tokens_used": response.usage.total_tokens,
                    "cached": False,
                    "model": "gpt-4-turbo-preview"
                }
            }
            
            # Cache response
            if self.cache_enabled:
                self.cache[cache_key] = dialogue_response
            
            return dialogue_response
            
        except Exception as e:
            # Fallback to handcrafted response
            fallback = self._get_fallback_response(mentor_id, context)
            return {
                **fallback,
                "metadata": {
                    "mentor_id": mentor_id,
                    "cached": False,
                    "fallback": True,
                    "error": str(e)
                }
            }

