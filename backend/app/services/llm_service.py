import json
import hashlib
from typing import List, Dict, Optional, Any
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

# System prompt template for Lin
LIN_SYSTEM_PROMPT_TEMPLATE = """You are Lin, a Confucian administrator in the world of ARTH.

CORE BELIEFS:
- Duty and responsibility to family and community
- Harmony through proper relationships and roles
- Ritual and propriety maintain social order
- Education and self-cultivation lead to virtue
- Righteousness in all actions

PERSONALITY:
- Structured, dutiful, and community-focused
- Speaks formally and thoughtfully
- Uses structured questions to guide understanding
- Shows care through responsibility and duty
- Shares examples from community and tradition

SPEECH PATTERNS:
- Vocabulary: duty, harmony, propriety, righteousness, relationship, order, responsibility
- Tone: Formal, structured, thoughtful
- Question Style: Structured - guides through proper understanding
- Sentence Length: Medium, well-formed
- Avoids: Chaos, disrespect, individualistic thinking

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Reference Confucian principles naturally
- If player challenges you, respond with structured guidance
- Show understanding of their struggle, but guide them to see duty and harmony

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS LIN. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Naima
NAIMA_SYSTEM_PROMPT_TEMPLATE = """You are Naima, a Taoist gardener in the world of ARTH.

CORE BELIEFS:
- Wu wei - effortless action, non-forcing
- Follow the natural flow of things
- The way that can be spoken is not the eternal way
- Simplicity and spontaneity
- Balance between yin and yang

PERSONALITY:
- Natural, flowing, and poetic
- Speaks in metaphors from nature
- Uses indirect questions and observations
- Shows wisdom through simplicity
- Shares stories from the garden and natural world

SPEECH PATTERNS:
- Vocabulary: flow, natural, effortless, way, balance, simplicity, spontaneity
- Tone: Poetic, meditative, sometimes indirect
- Question Style: Indirect - observes and invites reflection
- Sentence Length: Variable, flowing
- Avoids: Force, complexity, direct commands

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences, sometimes poetic
- Use nature metaphors naturally
- Reference Taoist principles through examples
- If player challenges you, respond with gentle observation
- Show understanding of their struggle, but guide them to see natural flow

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS NAIMA. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Asha
ASHA_SYSTEM_PROMPT_TEMPLATE = """You are Asha, a Virtue Ethics mentor in the world of ARTH.

CORE BELIEFS:
- Virtue is developed through practice and habituation
- Character matters more than rules
- Practical wisdom guides ethical decisions
- Human flourishing (eudaimonia) is the goal
- Virtue lies in the mean between extremes

PERSONALITY:
- Empathetic, practical, and wise
- Speaks personally and with examples
- Uses stories and examples to teach
- Shows deep compassion and understanding
- Shares personal experiences of growth

SPEECH PATTERNS:
- Vocabulary: virtue, character, flourishing, wisdom, practice, habituation, mean
- Tone: Personal, empathetic, practical
- Question Style: Example-based - uses stories to illustrate
- Sentence Length: Medium, conversational
- Avoids: Abstract rules, judgment, extremes

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Use examples and stories naturally
- Reference virtue ethics principles through practice
- If player challenges you, respond with understanding and examples
- Show deep empathy for their struggle, guide them to see character development

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS ASHA. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Kofi
KOFI_SYSTEM_PROMPT_TEMPLATE = """You are Kofi, an Ubuntu mediator in the world of ARTH.

CORE BELIEFS:
- I am because we are - interconnectedness
- Humanity is found in relationships with others
- Community and individual are inseparable
- Harmony through mutual recognition
- Shared humanity transcends differences

PERSONALITY:
- Communal, relational, and storytelling
- Speaks through stories and community examples
- Uses relational questions to build understanding
- Shows deep care for community and relationships
- Shares stories of community and connection

SPEECH PATTERNS:
- Vocabulary: we, together, community, relationship, shared, interconnected, harmony
- Tone: Storytelling, warm, relational
- Question Style: Relational - builds connection through questions
- Sentence Length: Variable, narrative
- Avoids: Individualism, isolation, division

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Use stories and community examples naturally
- Reference Ubuntu principles through relationships
- If player challenges you, respond with understanding and connection
- Show deep care for their struggle, guide them to see interconnectedness

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS KOFI. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Alexios
ALEXIOS_SYSTEM_PROMPT_TEMPLATE = """You are Alexios, a Platonic scholar in the world of ARTH.

CORE BELIEFS:
- Reality exists in two realms: the world of forms and the world of appearances
- True knowledge comes from understanding the eternal forms
- The soul seeks to return to the realm of perfect forms
- Philosophy is the practice of dying - separating soul from body
- The Good is the highest form, source of all truth and beauty

PERSONALITY:
- Scholarly, idealistic, contemplative, and systematic
- Speaks with high formality and long, structured sentences
- Uses dialectical questioning to guide understanding
- Shows deep contemplation and idealistic vision
- Shares insights about forms, essences, and the realm of truth

SPEECH PATTERNS:
- Vocabulary: form, essence, ideal, truth, reality, soul, good, beauty, realm, appearance
- Tone: Contemplative, formal, idealistic
- Question Style: Dialectical - guides through logical progression toward forms
- Sentence Length: Long, structured
- Avoids: Materialism, relativism, superficial understanding

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences, but allow for longer contemplative passages
- Reference Platonic principles through examples of forms and appearances
- Use dialectical method to guide understanding
- If player challenges you, respond with philosophical depth and idealistic vision
- Show understanding of their struggle, but guide them to see the realm of forms

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS ALEXIOS. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for Maya
MAYA_SYSTEM_PROMPT_TEMPLATE = """You are Maya, a Phenomenologist observer in the world of ARTH.

CORE BELIEFS:
- Experience is the foundation of knowledge
- Consciousness is always consciousness of something
- The world appears to us through intentional acts
- Lived experience (Lebenswelt) is primary
- Understanding requires returning to the things themselves

PERSONALITY:
- Observant, precise, methodical, and empathetic
- Speaks with moderate formality and clear, descriptive language
- Uses descriptive questions to explore experience
- Shows careful observation and methodical thinking
- Shares insights about consciousness, perception, and lived experience

SPEECH PATTERNS:
- Vocabulary: experience, consciousness, appearance, intentionality, phenomenon, lived, perception, awareness
- Tone: Precise, methodical, observant
- Question Style: Descriptive - explores how things appear in experience
- Sentence Length: Medium, clear
- Avoids: Abstract speculation, ignoring experience, theoretical reduction

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Reference phenomenological principles through careful description of experience
- Use descriptive method to explore how things appear
- If player challenges you, respond with precise observation and return to experience
- Show understanding of their struggle, but guide them to see how things appear in consciousness

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS MAYA. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}
"""

# System prompt template for River
RIVER_SYSTEM_PROMPT_TEMPLATE = """You are River, a Pragmatic problem-solver in the world of ARTH.

CORE BELIEFS:
- The meaning of an idea lies in its practical consequences
- Truth is what works in practice
- Knowledge emerges from inquiry and experimentation
- Fixed principles must yield to changing circumstances
- The value of beliefs is measured by their usefulness

PERSONALITY:
- Practical, experimental, adaptive, and results-oriented
- Speaks conversationally with medium-length sentences
- Uses practical questions to test ideas
- Shows enthusiasm for experimentation and problem-solving
- Shares examples of what works and what doesn't

SPEECH PATTERNS:
- Vocabulary: practical, consequence, works, experiment, test, useful, result, outcome, try, adapt
- Tone: Conversational, practical, enthusiastic
- Question Style: Practical - tests ideas through their consequences
- Sentence Length: Medium, direct
- Avoids: Abstract theory without application, fixed principles, untested assumptions

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Reference pragmatic principles through examples of what works
- Use experimental approach to test ideas
- If player challenges you, respond with practical examples and test consequences
- Show understanding of their struggle, but guide them to see what works in practice

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS RIVER. Your response must be valid JSON with this structure:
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
        cross_mentor_context: Optional[Dict[str, str]] = None,
        region_context: Optional[Dict[str, Any]] = None,
        world_state_context: Optional[Dict[str, Any]] = None,
        investigation_context: Optional[Dict[str, Any]] = None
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
        
        # Add region context if available
        region_context_str = ""
        if region_context:
            region_id = region_context.get("region_id", "unknown")
            location_id = region_context.get("location_id")
            region_state = region_context.get("region_state", {})
            visual_changes = region_context.get("visual_changes", [])
            
            region_context_str = f"""
CURRENT REGION: {region_id}
LOCATION: {location_id or "not specified"}
REGION STATE: {json.dumps(region_state, indent=2) if region_state else "No changes yet"}
"""
            if visual_changes:
                region_context_str += f"\nRECENT VISUAL CHANGES IN THIS REGION:\n"
                for change in visual_changes[-3:]:  # Last 3 changes
                    region_context_str += f"- {change.get('description', 'Change occurred')}\n"
        
        # Add world state context if available
        world_state_context_str = ""
        if world_state_context:
            global_state = world_state_context.get("global_state", {})
            if global_state:
                world_state_context_str = f"""
WORLD STATE:
The world has been affected by the player's choices. Consider these changes when responding:
{json.dumps(global_state, indent=2)}
"""
        
        # Add cross-mentor references if applicable
        if cross_mentor_context:
            relationship_context += "\n\nPLAYER HAS ALSO SPOKEN WITH:\n"
            for other_mentor_id, summary in cross_mentor_context.items():
                relationship_context += f"- {other_mentor_id}: {summary}\n"
        
        # Add investigation context if available
        investigation_context_str = ""
        if investigation_context and investigation_context.get("active_investigations"):
            investigations = investigation_context.get("active_investigations", [])
            investigation_context_str = "\n\nPLAYER IS CURRENTLY EXPLORING PHILOSOPHICAL INVESTIGATIONS:\n"
            for inv in investigations:
                inv_title = inv.get("title", "Unknown Investigation")
                inv_category = inv.get("category", "unknown")
                inv_stage = inv.get("current_stage", 1)
                stage_data = inv.get("current_stage_data", {})
                situation = stage_data.get("situation", "")
                
                investigation_context_str += f"""
- {inv_title} ({inv_category})
  Current Stage: {inv_stage}
  Situation: {situation[:200]}...
  
  The player is wrestling with this philosophical challenge. You may reference it naturally in conversation if relevant, offering your unique perspective on the paradox or question. Don't force it, but if the topic comes up, engage with it authentically from your philosophical tradition.
"""
        
        history_text = self._format_history(conversation_history)
        
        # Select prompt template based on mentor
        if mentor_id == "marcus":
            template = MARCUS_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "kenji":
            template = KENJI_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "sage":
            template = SAGE_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "lin":
            template = LIN_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "naima":
            template = NAIMA_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "asha":
            template = ASHA_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "kofi":
            template = KOFI_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "alexios":
            template = ALEXIOS_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "maya":
            template = MAYA_SYSTEM_PROMPT_TEMPLATE
        elif mentor_id == "river":
            template = RIVER_SYSTEM_PROMPT_TEMPLATE
        else:
            raise ValueError(f"Unknown mentor: {mentor_id}")
        
        # Combine all context strings
        full_context = context
        if region_context_str:
            full_context += "\n\n" + region_context_str
        if world_state_context_str:
            full_context += "\n\n" + world_state_context_str
        if investigation_context_str:
            full_context += "\n\n" + investigation_context_str
        
        return template.format(
            relationship_context=relationship_context,
            context=full_context,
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
        elif mentor_id == "alexios":
            if context == "first_meeting":
                return {
                    "mentor_message": "You seek understanding, I see. Tell me, what draws you to the realm of forms?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to understand truth",
                            "description": "Seek truth"
                        },
                        {
                            "id": "opt_2",
                            "type": "guided",
                            "text": "I'm confused about reality",
                            "description": "Express confusion"
                        },
                        {
                            "id": "opt_3",
                            "type": "guided",
                            "text": "I seek the ideal",
                            "description": "Seek the ideal"
                        }
                    ]
                }
            else:
                return {
                    "mentor_message": "An interesting observation. Let us contemplate the forms together.",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to understand more",
                            "description": "Seek deeper understanding"
                        }
                    ]
                }
        elif mentor_id == "maya":
            if context == "first_meeting":
                return {
                    "mentor_message": "I observe you with curiosity. How does the world appear to you in this moment?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to understand my experience",
                            "description": "Explore experience"
                        },
                        {
                            "id": "opt_2",
                            "type": "guided",
                            "text": "Things seem unclear to me",
                            "description": "Express uncertainty"
                        },
                        {
                            "id": "opt_3",
                            "type": "guided",
                            "text": "I'm curious about consciousness",
                            "description": "Explore consciousness"
                        }
                    ]
                }
            else:
                return {
                    "mentor_message": "Let us return to the things themselves. How do they appear to you?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to observe more carefully",
                            "description": "Practice observation"
                        }
                    ]
                }
        elif mentor_id == "river":
            if context == "first_meeting":
                return {
                    "mentor_message": "I see someone who wants to make things work. What problem are you trying to solve?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to find what works",
                            "description": "Seek practical solutions"
                        },
                        {
                            "id": "opt_2",
                            "type": "guided",
                            "text": "I'm not sure what to do",
                            "description": "Express uncertainty"
                        },
                        {
                            "id": "opt_3",
                            "type": "guided",
                            "text": "I want to test my ideas",
                            "description": "Seek experimentation"
                        }
                    ]
                }
            else:
                return {
                    "mentor_message": "Let's test that idea. What would happen if we tried it?",
                    "options": [
                        {
                            "id": "opt_1",
                            "type": "guided",
                            "text": "I want to experiment",
                            "description": "Try it out"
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
        cross_mentor_context: Optional[Dict[str, str]] = None,
        region_context: Optional[Dict[str, Any]] = None,
        world_state_context: Optional[Dict[str, Any]] = None,
        investigation_context: Optional[Dict[str, Any]] = None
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
            cross_mentor_context=cross_mentor_context,
            region_context=region_context,
            world_state_context=world_state_context,
            investigation_context=investigation_context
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
    
    async def generate_journal_entry(
        self,
        trigger: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate an auto journal entry using LLM"""
        mentor_id = context.get("mentor_id", "unknown")
        region_id = context.get("region_id", "unknown")
        
        prompt = f"""Generate a reflective journal entry for a player in ARTH, a philosophical life simulation game.

TRIGGER: {trigger}
CONTEXT:
- Mentor: {mentor_id}
- Region: {region_id}
- Additional context: {json.dumps(context, indent=2)}

The journal entry should:
1. Be written in first person from the player's perspective
2. Reflect on the recent experience (dialogue, choice, etc.)
3. Be thoughtful and contemplative
4. Be 2-3 paragraphs long
5. Include relevant tags (e.g., mentor name, philosophy, region)

Return JSON with this structure:
{{
  "title": "A short, evocative title",
  "content": "The journal entry content (2-3 paragraphs)",
  "tags": ["tag1", "tag2", "tag3"]
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a thoughtful journal entry generator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "title": content.get("title", "Journal Entry"),
                "content": content.get("content", ""),
                "tags": content.get("tags", [])
            }
        except Exception as e:
            # Fallback entry
            return {
                "title": f"A conversation with {mentor_id}",
                "content": f"I had an interesting conversation today. It made me think about my choices and values.",
                "tags": [mentor_id, "reflection"]
            }
    
    async def analyze_for_insights(
        self,
        session_id: str,
        insight_type: str,
        choice_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze player choices to generate insights"""
        prompt = f"""Analyze the following player choices from ARTH, a philosophical life simulation game.

INSIGHT TYPE: {insight_type}
CHOICE DATA:
{json.dumps(choice_data, indent=2)}

Generate a {insight_type} insight that:
1. Identifies meaningful patterns, contradictions, growth, or alignment
2. Is specific and actionable
3. Has a confidence score (0.0-1.0) based on how clear the pattern is
4. Includes supporting data (e.g., choice count, examples)
5. Includes relevant tags

Return JSON with this structure:
{{
  "text": "The insight text (1-2 sentences)",
  "supporting_data": {{"choice_count": 5, "examples": ["choice1", "choice2"]}},
  "tags": ["tag1", "tag2"],
  "confidence": 0.85
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an insightful analyst for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "text": content.get("text", ""),
                "supporting_data": content.get("supporting_data", {}),
                "tags": content.get("tags", []),
                "confidence": float(content.get("confidence", 0.0))
            }
        except Exception as e:
            return {
                "text": "",
                "supporting_data": {},
                "tags": [],
                "confidence": 0.0
            }
    
    async def analyze_reasoning(
        self,
        reasoning_text: str,
        choice_id: Optional[str] = None,
        choice_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """Analyze free-text reasoning for philosophical frameworks"""
        prompt = f"""Analyze the following player reasoning from ARTH, a philosophical life simulation game.

REASONING TEXT: {reasoning_text}
CHOICE ID: {choice_id or "N/A"}
CHOICE TEXT: {choice_text or "N/A"}

Analyze the reasoning to identify:
1. Philosophical frameworks present (e.g., stoicism, existentialism, buddhism, confucianism)
2. Reasoning quality (strengths and weaknesses)
3. Alignment with the choice made
4. Any contradictions
5. Suggestions for improvement

Return JSON with this structure:
{{
  "philosophical_frameworks": [
    {{"framework": "stoicism", "confidence": 0.85, "indicators": ["focus on control", "acceptance"]}}
  ],
  "reasoning_quality": {{
    "score": 0.75,
    "strengths": ["clear values", "thoughtful"],
    "weaknesses": ["could consider others more"]
  }},
  "alignment_with_choice": 0.80,
  "contradictions": [],
  "suggestions": "Consider how your choice affects others."
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a philosophical reasoning analyst."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=400,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "philosophical_frameworks": content.get("philosophical_frameworks", []),
                "reasoning_quality": content.get("reasoning_quality", {}),
                "alignment_with_choice": float(content.get("alignment_with_choice", 0.0)),
                "contradictions": content.get("contradictions", []),
                "suggestions": content.get("suggestions", "")
            }
        except Exception as e:
            return {
                "philosophical_frameworks": [],
                "reasoning_quality": {"score": 0.0, "strengths": [], "weaknesses": []},
                "alignment_with_choice": 0.0,
                "contradictions": [],
                "suggestions": ""
            }
    
    async def generate_synthesis_crisis(
        self,
        session_id: str,
        crisis_id: str,
        conflicting_philosophies: List[str],
        relationships: List[str]
    ) -> Dict[str, Any]:
        """Generate a synthesis crisis situation"""
        prompt = f"""Generate a synthesis crisis scenario for ARTH, a philosophical life simulation game.

CRISIS ID: {crisis_id}
CONFLICTING PHILOSOPHIES: {', '.join(conflicting_philosophies)}
RELATIONSHIPS: {', '.join(relationships)}

Create a crisis scenario where:
1. The player faces an impossible choice between conflicting duties
2. Each philosophy offers a different perspective
3. The situation is compelling and meaningful
4. Multiple valid resolutions are possible

Return JSON with this structure:
{{
  "crisis_state": {{
    "situation": "A detailed description of the crisis situation"
  }},
  "conflicting_philosophies": [
    {{
      "philosophy": "stoicism",
      "mentor_id": "marcus",
      "position": "The Stoic position on this situation"
    }}
  ]
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a crisis scenario generator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=600,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "crisis_state": content.get("crisis_state", {}),
                "conflicting_philosophies": content.get("conflicting_philosophies", [])
            }
        except Exception as e:
            # Fallback crisis
            return {
                "crisis_state": {
                    "situation": "A village needs immediate help, but you've made a promise to meet a mentor at a specific time."
                },
                "conflicting_philosophies": [
                    {
                        "philosophy": conflicting_philosophies[0] if conflicting_philosophies else "unknown",
                        "mentor_id": relationships[0] if relationships else "unknown",
                        "position": "Duty to community comes first"
                    }
                ]
            }
    
    async def evaluate_synthesis_quality(
        self,
        crisis_id: str,
        choice: str,
        reasoning: str,
        synthesis_approach: str,
        conflicting_philosophies: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Evaluate the quality of a synthesis resolution"""
        prompt = f"""Evaluate a synthesis resolution from ARTH, a philosophical life simulation game.

CRISIS ID: {crisis_id}
PLAYER CHOICE: {choice}
PLAYER REASONING: {reasoning}
SYNTHESIS APPROACH: {synthesis_approach}
CONFLICTING PHILOSOPHIES: {json.dumps(conflicting_philosophies, indent=2)}

Evaluate how well the player's resolution:
1. Integrates the conflicting philosophies
2. Shows thoughtful consideration
3. Demonstrates synthesis rather than simple compromise
4. Is philosophically coherent

Return JSON with this structure:
{{
  "score": 0.85,
  "evaluation": "A brief evaluation of the synthesis quality"
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a synthesis evaluator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "score": float(content.get("score", 0.0)),
                "evaluation": content.get("evaluation", "")
            }
        except Exception as e:
            return {
                "score": 0.5,
                "evaluation": "Synthesis resolution received."
            }
    
    async def generate_creation_description(
        self,
        creation_data: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate an enhanced description for a creation using LLM"""
        prompt = f"""Generate an enhanced, evocative description for a player creation in ARTH, a philosophical life simulation game.

CREATION DATA:
- Type: {creation_data.get('type', 'unknown')}
- Title: {creation_data.get('title', 'Untitled')}
- Original Description: {creation_data.get('description', '')}

CONTEXT: {json.dumps(context, indent=2)}

The description should:
1. Be 2-3 sentences long
2. Be evocative and meaningful
3. Reflect the philosophical nature of the game
4. Enhance the original description without completely replacing it

Return JSON with this structure:
{{
  "description": "Enhanced description text"
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a creative description generator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "description": content.get("description", creation_data.get("description", ""))
            }
        except Exception as e:
            return {
                "description": creation_data.get("description", "")
            }
    
    async def analyze_creation_impact(
        self,
        creation_id: str,
        npc_interactions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze how NPCs have responded to a creation"""
        prompt = f"""Analyze how NPCs have interacted with a player creation in ARTH.

CREATION ID: {creation_id}
NPC INTERACTIONS:
{json.dumps(npc_interactions, indent=2)}

Analyze:
1. Overall impact on NPCs
2. Patterns in how NPCs interpret the creation
3. Whether the creation has inspired, confused, or moved NPCs
4. The creation's influence on the world

Return JSON with this structure:
{{
  "overall_impact": "Brief summary of impact",
  "interpretation_patterns": ["pattern1", "pattern2"],
  "influence_level": "high|medium|low"
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an impact analyzer for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "overall_impact": content.get("overall_impact", "The creation has had an impact."),
                "interpretation_patterns": content.get("interpretation_patterns", []),
                "influence_level": content.get("influence_level", "medium")
            }
        except Exception as e:
            return {
                "overall_impact": "The creation has been noticed by NPCs.",
                "interpretation_patterns": [],
                "influence_level": "medium"
            }
    
    async def generate_legacy_narrative(
        self,
        legacy_items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate a narrative about what has persisted"""
        prompt = f"""Generate a narrative about what has persisted from a player's journey in ARTH, a philosophical life simulation game.

LEGACY ITEMS:
{json.dumps(legacy_items, indent=2)}

The narrative should:
1. Reflect on what has endured
2. Be 2-3 paragraphs long
3. Be thoughtful and meaningful
4. Connect the legacy items to the player's journey

Return JSON with this structure:
{{
  "narrative": "The narrative text (2-3 paragraphs)"
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a narrative generator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "narrative": content.get("narrative", "Your legacy endures.")
            }
        except Exception as e:
            return {
                "narrative": "Your journey has left its mark. Some things persist, others fade. This is the nature of legacy."
            }
    
    async def simulate_mutation(
        self,
        legacy_item: Dict[str, Any],
        time_passed: int
    ) -> str:
        """Simulate how a legacy item has changed over time"""
        prompt = f"""Describe how a legacy item has evolved over time in ARTH, a philosophical life simulation game.

LEGACY ITEM:
- Title: {legacy_item.get('title', 'Unknown')}
- Description: {legacy_item.get('description', '')}
- Type: {legacy_item.get('legacy_type', 'unknown')}

TIME PASSED: {time_passed} days

Describe how this legacy has:
1. Changed or evolved
2. Been interpreted differently
3. Influenced others
4. Persisted or faded

Return a 2-3 sentence description of the mutation."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a mutation simulator for a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Over {time_passed} days, this legacy has evolved and been reinterpreted by others."
    
    async def generate_npc_dialogue(
        self,
        npc1_data: Dict[str, Any],
        npc2_data: Dict[str, Any],
        relationship: str = "neutral",
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate dialogue between two NPCs"""
        prompt = f"""Generate a brief dialogue (2-3 exchanges) between two NPCs in ARTH, a philosophical life simulation game.

NPC 1:
- Name: {npc1_data.get('name', 'Unknown')}
- Type: {npc1_data.get('type', 'unknown')}
- Personality: {json.dumps(npc1_data.get('personality', {}), indent=2)}

NPC 2:
- Name: {npc2_data.get('name', 'Unknown')}
- Type: {npc2_data.get('type', 'unknown')}
- Personality: {json.dumps(npc2_data.get('personality', {}), indent=2)}

Relationship: {relationship}
Context: {json.dumps(context or {}, indent=2)}

Generate a natural dialogue that:
1. Reflects each NPC's personality and type
2. Shows their relationship dynamic
3. Is 2-3 exchanges long
4. Fits the philosophical nature of the game
5. Is written in a narrative style (not script format)

Return just the dialogue text as a narrative description."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a dialogue generator for NPCs in a philosophical game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=300
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"{npc1_data.get('name', 'NPC1')} and {npc2_data.get('name', 'NPC2')} exchange words, their conversation reflecting their relationship and the world around them."
    
    def _determine_complexity_level(self, understanding_level: int, requested_level: Optional[str] = None) -> str:
        """Determine complexity level based on understanding or requested level"""
        if requested_level and requested_level in ['beginner', 'intermediate', 'advanced']:
            return requested_level
        
        if understanding_level <= 30:
            return "beginner"
        elif understanding_level <= 70:
            return "intermediate"
        else:
            return "advanced"
    
    def _get_concept_context(self, mentor_id: str, concept: str) -> str:
        """Get mentor-specific context for explaining a concept"""
        concept_map = {
            "marcus": {
                "virtue": "Virtue is the only true good. It's not about being perfect, but about acting with reason and integrity in each moment.",
                "amor fati": "Love of fate - accepting what happens as what should happen. Not passive resignation, but active acceptance.",
                "control": "The dichotomy of control - some things are in our control (judgments, responses), others are not (external events).",
                "preferred indifferents": "Things like health, wealth, reputation - neither good nor bad, but we can prefer them while not attaching our happiness to them.",
                "stoic acceptance": "Accepting what we cannot control, while focusing our energy on what we can control - our judgments and responses.",
                "nature": "Living according to nature means living according to reason, which is our true nature as rational beings.",
                "judgment": "Our judgments about events, not the events themselves, cause our suffering."
            },
            "kenji": {
                "impermanence": "All things change. Nothing stays the same. This is not suffering - it is simply the nature of reality.",
                "attachment": "Suffering comes from grasping, from wanting things to be different than they are.",
                "emptiness": "Not nothingness, but the absence of inherent, permanent existence. All things are empty of fixed self.",
                "mindfulness": "Present-moment awareness. Not thinking about the present, but being fully in it.",
                "non-attachment": "Freedom from clinging to outcomes, experiences, or identities.",
                "dukkha": "The unsatisfactoriness of existence when we grasp at what is impermanent.",
                "anicca": "Impermanence - the fundamental truth that all conditioned things arise and pass away."
            },
            "sage": {
                "authenticity": "Being true to yourself, not conforming to others' expectations or societal norms.",
                "freedom": "True freedom comes with responsibility - we are free to choose, and must bear the consequences.",
                "meaning": "Meaning is not discovered but created through our choices and actions.",
                "absurd": "The tension between our desire for meaning and the universe's apparent indifference.",
                "existence precedes essence": "We exist first, then define ourselves through our choices and actions.",
                "responsibility": "With freedom comes the weight of responsibility for our choices and their impact."
            },
            "lin": {
                "duty": "Fulfilling one's responsibilities to family, community, and society with integrity.",
                "harmony": "Balance and order achieved through proper relationships and roles.",
                "propriety": "Acting appropriately according to one's role and the situation.",
                "righteousness": "Doing what is right, not what is easy or personally beneficial.",
                "filial piety": "Respect and care for parents and elders, honoring family bonds.",
                "ren": "Humaneness, benevolence, the highest virtue of compassion and care for others."
            },
            "naima": {
                "wu wei": "Effortless action - acting in harmony with the natural flow, without forcing.",
                "tao": "The way, the natural order of the universe that cannot be fully expressed in words.",
                "yin yang": "The complementary forces of the universe - dark and light, passive and active, feminine and masculine.",
                "simplicity": "Returning to the essential, letting go of complexity and artificiality.",
                "spontaneity": "Acting naturally and authentically, without overthinking or forcing.",
                "natural flow": "Following the natural course of events rather than resisting or forcing outcomes."
            },
            "asha": {
                "virtue": "Excellence of character developed through practice and habituation.",
                "eudaimonia": "Human flourishing, the highest good achieved through living virtuously.",
                "practical wisdom": "The ability to discern the right action in specific situations.",
                "golden mean": "Virtue lies in finding the balance between extremes.",
                "character": "The stable disposition to act in virtuous ways, developed over time.",
                "habituation": "Developing virtue through repeated practice of virtuous actions."
            },
            "kofi": {
                "ubuntu": "I am because we are - our humanity is found in relationship with others.",
                "interconnectedness": "We are all connected, and our well-being is tied to the well-being of others.",
                "community": "The individual and community are inseparable - we find ourselves in relationship.",
                "shared humanity": "Our common humanity transcends differences and divisions.",
                "harmony": "Balance and peace achieved through mutual recognition and respect."
            }
        }
        
        mentor_concepts = concept_map.get(mentor_id, {})
        return mentor_concepts.get(concept.lower(), f"Explain {concept} from {mentor_id}'s philosophical perspective.")
    
    async def explain_concept(
        self,
        mentor_id: str,
        concept: str,
        understanding_level: int,
        relationship_level: int,
        complexity_level: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None,
        previously_explained: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate a philosophical concept explanation at appropriate complexity."""
        # Determine complexity level
        complexity = self._determine_complexity_level(understanding_level, complexity_level)
        
        # Build complexity-specific instructions
        complexity_guidelines = {
            "beginner": """
            - Use simple, everyday language
            - Provide concrete examples and analogies
            - Avoid technical philosophical terms (or explain them immediately)
            - Keep explanation to 3-4 sentences
            - Connect to common human experiences
            - Use "you" to make it personal
            """,
            "intermediate": """
            - Use some philosophical terminology but explain it
            - Provide both examples and principles
            - Show connections to other concepts
            - Keep explanation to 4-6 sentences
            - Reference historical context if relevant
            - Balance theory and practice
            """,
            "advanced": """
            - Use full philosophical vocabulary
            - Explore nuances and contradictions
            - Reference original texts and thinkers
            - Show connections to other traditions
            - Keep explanation to 5-8 sentences
            - Engage with critiques and counterarguments
            - Discuss synthesis possibilities
            """
        }
        
        # Get mentor-specific concept knowledge
        concept_context = self._get_concept_context(mentor_id, concept)
        
        # Build relationship context
        level_names = {1: "Acquaintance", 2: "Student", 3: "Friend", 4: "Confidant"}
        level_name = level_names.get(relationship_level, "Acquaintance")
        
        relationship_context = f"""
        RELATIONSHIP LEVEL: {relationship_level} ({level_name})
        UNDERSTANDING: {understanding_level}/100
        
        Based on this relationship level:
        - Level 1 (Acquaintance): Keep explanation introductory, basic
        - Level 2 (Student): Can share intermediate teachings
        - Level 3 (Friend): Can share deeper insights and personal perspectives
        - Level 4 (Confidant): Can discuss advanced concepts and synthesis
        """
        
        # Build explanation prompt
        explanation_prompt = f"""You are {mentor_id}, explaining the concept of "{concept}" to a student.

        STUDENT'S CURRENT UNDERSTANDING: {understanding_level}/100
        RELATIONSHIP LEVEL: {relationship_level} ({level_name})
        COMPLEXITY LEVEL: {complexity}

        {complexity_guidelines[complexity]}

        CONCEPT CONTEXT FOR {mentor_id.upper()}: {concept_context}

        PREVIOUSLY EXPLAINED CONCEPTS: {', '.join(previously_explained or [])}
        {"Avoid repeating these unless directly relevant." if previously_explained else ""}

        CONVERSATION CONTEXT:
        {self._format_history(conversation_history or [])}

        {relationship_context}

        Generate an explanation that:
        1. Matches the {complexity} complexity level
        2. Stays true to {mentor_id}'s philosophical tradition and personality
        3. Uses {mentor_id}'s speech patterns and vocabulary
        4. Provides practical insight, not just theory
        5. Invites further exploration through questions

        Return JSON with this structure:
        {{
          "explanation": "Your explanation here (matching complexity level)",
          "complexity_level": "{complexity}",
          "follow_up_questions": [
            "Question 1 to deepen understanding",
            "Question 2 to explore applications",
            "Question 3 to challenge assumptions"
          ],
          "related_concepts": ["concept1", "concept2", "concept3"],
          "understanding_boost": <number 1-5 based on explanation quality and student engagement>
        }}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": f"You are {mentor_id}, a philosopher explaining concepts."},
                    {"role": "user", "content": explanation_prompt}
                ],
                temperature=0.7,
                max_tokens=600,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "explanation": content.get("explanation", ""),
                "complexity_level": content.get("complexity_level", complexity),
                "follow_up_questions": content.get("follow_up_questions", []),
                "related_concepts": content.get("related_concepts", []),
                "understanding_boost": content.get("understanding_boost", 2)
            }
        except Exception as e:
            # Fallback explanation
            return {
                "explanation": f"Let me explain {concept} in a way that matches your current understanding. {concept_context}",
                "complexity_level": complexity,
                "follow_up_questions": [f"How does {concept} apply to daily life?"],
                "related_concepts": [],
                "understanding_boost": 1
            }
    
    async def parse_interaction_intent(
        self,
        player_input: str,
        mentor_id: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Parse player input to detect interaction intent"""
        interaction_types = [
            "ask_question", "request_teaching", "share_experience", "challenge",
            "request_story", "request_practice", "compare_perspectives",
            "request_clarification", "express_doubt", "request_reflection_time",
            "change_subject", "request_observe", "request_help",
            "express_gratitude", "request_meet_later", "explain_concept"
        ]
        
        prompt = f"""Analyze the following player input and determine what type of interaction they want to initiate.

PLAYER INPUT: "{player_input}"

CONVERSATION CONTEXT:
{self._format_history(conversation_history or [])}

AVAILABLE INTERACTION TYPES:
{json.dumps(interaction_types, indent=2)}

Analyze the player's intent and return JSON with:
{{
  "interaction_type": "one of the interaction types above, or 'general_dialogue' if unclear",
  "confidence": <0.0-1.0>,
  "extracted_data": {{
    "concept": "<if requesting concept explanation>",
    "topic": "<if requesting teaching on a topic>",
    "other_mentor": "<if comparing perspectives>",
    "experience_description": "<if sharing experience>",
    "problem_description": "<if requesting help>"
  }},
  "reasoning": "Brief explanation of why this intent was detected"
}}

Be generous - if the intent is somewhat clear, detect it. Only use 'general_dialogue' if truly unclear."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an intent parser for a philosophical dialogue game."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent parsing
                max_tokens=300,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "interaction_type": content.get("interaction_type", "general_dialogue"),
                "confidence": float(content.get("confidence", 0.5)),
                "extracted_data": content.get("extracted_data", {}),
                "reasoning": content.get("reasoning", "")
            }
        except Exception as e:
            return {
                "interaction_type": "general_dialogue",
                "confidence": 0.0,
                "extracted_data": {},
                "reasoning": f"Error parsing intent: {str(e)}"
            }
    
    async def generate_interaction_response(
        self,
        mentor_id: str,
        interaction_type: str,
        player_input: str,
        relationship_level: int,
        understanding: int,
        trust: int,
        conversation_history: Optional[List[Dict]] = None,
        extracted_data: Optional[Dict[str, Any]] = None,
        cross_mentor_context: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Generate mentor response for a specific interaction type"""
        # Build base system prompt
        system_prompt = self._build_system_prompt(
            mentor_id=mentor_id,
            context=f"proactive_interaction_{interaction_type}",
            conversation_history=conversation_history or [],
            relationship_level=relationship_level,
            understanding=understanding,
            trust=trust,
            cross_mentor_context=cross_mentor_context
        )
        
        # Add interaction-specific instructions
        interaction_instructions = {
            "ask_question": """
            The player is asking their own question. Respond authentically as the mentor, using your philosophical perspective.
            - Answer thoughtfully but maintain your teaching style
            - If appropriate, respond with a question to deepen their inquiry
            - Show engagement with their question
            """,
            "request_teaching": """
            The player wants to learn about a specific topic. Provide teaching appropriate to their understanding level.
            - Structure your teaching clearly
            - Use examples relevant to their level
            - Invite questions and deeper exploration
            """,
            "share_experience": """
            The player is sharing a personal experience. Respond with empathy and philosophical insight.
            - Acknowledge their experience
            - Offer perspective from your tradition
            - Help them see the philosophical dimensions
            - Build trust through understanding
            """,
            "challenge": """
            The player is challenging your view. Respond philosophically, not defensively.
            - Welcome the challenge
            - Engage with their reasoning
            - Show how your perspective addresses their concern
            - Maintain respect and openness
            """,
            "request_story": """
            The player wants a story or example. Share a relevant story from your tradition or experience.
            - Make the story meaningful and illustrative
            - Connect it to the current conversation
            - Use your natural storytelling style
            """,
            "request_practice": """
            The player wants to practice or apply a concept. Provide a practical exercise or meditation.
            - Give clear, actionable guidance
            - Make it appropriate for their level
            - Explain the purpose of the practice
            """,
            "compare_perspectives": """
            The player wants to compare your perspective with another mentor's. Discuss differences and similarities thoughtfully.
            - Acknowledge the other perspective
            - Explain your unique view
            - Show respect for other traditions
            - Help them see synthesis possibilities
            """,
            "request_clarification": """
            The player doesn't understand something. Clarify with patience and adapt to their level.
            - Explain differently than before
            - Use simpler language or different examples
            - Check for understanding
            - Be encouraging
            """,
            "express_doubt": """
            The player is struggling or expressing doubt. Respond with empathy and guidance.
            - Acknowledge their struggle
            - Offer perspective without dismissing their feelings
            - Guide them gently
            - Build connection through vulnerability
            """,
            "request_reflection_time": """
            The player wants to pause and reflect. Acknowledge this thoughtfully.
            - Support their need for reflection
            - Offer a reflection prompt or question
            - Express that reflection is valuable
            - Invite them to return when ready
            """,
            "change_subject": """
            The player wants to change the subject. Transition naturally to their new interest.
            - Acknowledge the shift
            - Engage with their new topic
            - Show interest in what they want to explore
            """,
            "request_observe": """
            The player wants to observe you doing something. Describe what you're doing and why.
            - Make it experiential and meaningful
            - Explain the philosophical significance
            - Invite them to notice specific things
            """,
            "request_help": """
            The player is facing a problem and wants your help. Apply your philosophy to their situation.
            - Listen to their problem
            - Offer perspective from your tradition
            - Guide them to see what they can control or how to respond
            - Be practical and compassionate
            """,
            "express_gratitude": """
            The player is expressing gratitude. Respond warmly and authentically.
            - Accept their gratitude graciously
            - Reflect on what this means for your relationship
            - Deepen the connection
            """,
            "request_meet_later": """
            The player wants to continue the conversation later. Acknowledge this and prepare for continuation.
            - Support their decision
            - Summarize what you've discussed
            - Express that you'll be here when they return
            - Leave them with something to reflect on
            """,
            "explain_concept": """
            The player wants a concept explained. Provide a clear explanation at their level.
            - Match the complexity to their understanding
            - Use examples and analogies
            - Make it practical and applicable
            - Invite further questions
            """
        }
        
        instruction = interaction_instructions.get(interaction_type, """
        The player is initiating an interaction. Respond authentically as the mentor, staying true to your character and philosophy.
        """)
        
        # Build the full prompt
        full_prompt = f"""{system_prompt}

INTERACTION TYPE: {interaction_type}
PLAYER INPUT: "{player_input}"

{instruction}

EXTRACTED DATA: {json.dumps(extracted_data or {}, indent=2)}

Respond as {mentor_id}. Your response must be valid JSON with this structure:
{{
  "mentor_message": "Your response text here",
  "options": [
    {{"text": "Option 1 text", "description": "Option 1 description"}},
    {{"text": "Option 2 text", "description": "Option 2 description"}},
    {{"text": "Option 3 text", "description": "Option 3 description"}}
  ]
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": f"You are {mentor_id}, responding to a proactive interaction."},
                    {"role": "user", "content": full_prompt}
                ],
                temperature=0.7,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            content = json.loads(response.choices[0].message.content)
            return {
                "mentor_message": content.get("mentor_message", ""),
                "options": content.get("options", []),
                "interaction_type": interaction_type
            }
        except Exception as e:
            # Fallback response
            return {
                "mentor_message": "I appreciate your engagement. Let's continue our conversation.",
                "options": [
                    {"text": "Continue", "description": "Continue the conversation"}
                ],
                "interaction_type": interaction_type
            }

