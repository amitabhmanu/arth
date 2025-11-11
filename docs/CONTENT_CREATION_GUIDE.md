# ARTH Content Creation Guide

**Version:** 1.0  
**Last Updated:** January 2025  
**Purpose:** Guide for adding narrative content to ARTH Phase 2+

---

## Table of Contents

1. [Content Architecture Overview](#content-architecture-overview)
2. [Adding Mentor Introduction Sequences](#adding-mentor-introduction-sequences)
3. [Creating Mentor-Specific Questlines](#creating-mentor-specific-questlines)
4. [Relationship Progression Moments](#relationship-progression-moments)
5. [Cross-Mentor Dialogue References](#cross-mentor-dialogue-references)
6. [Choice Moments with Impact](#choice-moments-with-impact)
7. [Content File Structure](#content-file-structure)
8. [Best Practices](#best-practices)

---

## Content Architecture Overview

ARTH uses a **hybrid content system**:

1. **Structured Data** (JSON files) - Defines mentors, triggers, and narrative beats
2. **LLM Generation** - Creates dynamic dialogue based on context
3. **Context Strings** - Guide LLM to generate appropriate content

### How It Works

```
Player Action → Context Determined → LLM Prompt Built → Dialogue Generated
     ↓                ↓                      ↓                    ↓
  Choice        Relationship Level    System Prompt      Mentor Response
  Dialogue      Cross-Mentor Context  Conversation Hist  + Options
```

---

## Adding Mentor Introduction Sequences

### Method 1: Enhanced Context Strings

The `context` parameter in dialogue API calls controls what the LLM generates. Add introduction sequences by using specific context values:

**Backend Implementation:**

```python
# In DialogueService.start_dialogue()
context_map = {
    "first_meeting": "This is the first time the player has met this mentor. Create an introduction that establishes the mentor's personality and philosophy naturally.",
    "first_meeting_marcus": "Marcus notices the player seems lost. He approaches calmly and offers wisdom about finding peace in uncertainty.",
    "first_meeting_kenji": "Kenji appears as if from nowhere, sitting in meditation. He opens his eyes and asks a paradoxical question about the path.",
    "first_meeting_sage": "Sage is creating art when the player arrives. They look up, intense and passionate, and challenge the player about meaning."
}
```

**Usage:**

```python
# When starting dialogue with a new mentor
if not relationship:  # First meeting
    context = f"first_meeting_{mentor_id}"
else:
    context = "continue"
```

### Method 2: Structured Introduction Data

Create introduction sequences in JSON:

**File:** `backend/data/narrative/introductions.json`

```json
{
  "marcus": {
    "first_meeting": {
      "trigger": "relationship_level == 1 AND dialogue_count == 0",
      "context": "first_meeting_marcus",
      "narrative_hook": "You find Marcus sitting by a quiet stream, lost in thought. He notices your presence and turns with a calm, knowing smile.",
      "mentor_opening": "I see you carry the weight of questions. Tell me, what brings you to this place of reflection?",
      "relationship_impact": {
        "understanding_delta": 0,
        "trust_delta": 0,
        "impact_delta": 0
      }
    }
  },
  "kenji": {
    "first_meeting": {
      "trigger": "relationship_level == 1 AND dialogue_count == 0",
      "context": "first_meeting_kenji",
      "narrative_hook": "A figure in simple robes sits in perfect stillness. As you approach, they open their eyes - not startled, but aware.",
      "mentor_opening": "The path finds those who seek. Or does the seeker find the path?",
      "relationship_impact": {
        "understanding_delta": 0,
        "trust_delta": 0,
        "impact_delta": 0
      }
    }
  },
  "sage": {
    "first_meeting": {
      "trigger": "relationship_level == 1 AND dialogue_count == 0",
      "context": "first_meeting_sage",
      "narrative_hook": "In a studio filled with half-finished canvases, Sage looks up from their work. Their eyes burn with intensity.",
      "mentor_opening": "Another soul searching for meaning? Tell me - do you create it, or wait for it to find you?",
      "relationship_impact": {
        "understanding_delta": 0,
        "trust_delta": 0,
        "impact_delta": 0
      }
    }
  }
}
```

**Load and Use:**

```python
# In DialogueService
import json
from pathlib import Path

def load_introduction(mentor_id: str) -> dict:
    intro_file = Path(__file__).parent.parent / "data" / "narrative" / "introductions.json"
    with open(intro_file) as f:
        intros = json.load(f)
    return intros.get(mentor_id, {}).get("first_meeting", {})
```

---

## Creating Mentor-Specific Questlines

### Questline Structure

Create questlines as sequences of narrative beats:

**File:** `backend/data/narrative/questlines.json`

```json
{
  "marcus": {
    "questline_1": {
      "name": "The Nature of Control",
      "description": "Marcus teaches about focusing on what you can control",
      "relationship_level_required": 1,
      "beats": [
        {
          "id": "marcus_control_1",
          "sequence": 1,
          "context": "teaching_control",
          "mentor_message_template": "Consider this: What is truly within your control?",
          "relationship_impact": {
            "understanding_delta": 5,
            "trust_delta": 2,
            "impact_delta": 3
          },
          "unlocks_next": "marcus_control_2"
        },
        {
          "id": "marcus_control_2",
          "sequence": 2,
          "context": "teaching_control_deep",
          "requires_choice": "marcus_control_1",
          "mentor_message_template": "You begin to see. Now, what happens when you try to control what you cannot?",
          "relationship_impact": {
            "understanding_delta": 8,
            "trust_delta": 5,
            "impact_delta": 6
          }
        }
      ]
    }
  },
  "kenji": {
    "questline_1": {
      "name": "The Path of Impermanence",
      "description": "Kenji introduces the concept of impermanence through paradox",
      "relationship_level_required": 1,
      "beats": [
        {
          "id": "kenji_impermanence_1",
          "sequence": 1,
          "context": "teaching_impermanence",
          "mentor_message_template": "Everything changes. Even this moment. Can you hold it?",
          "relationship_impact": {
            "understanding_delta": 5,
            "trust_delta": 3,
            "impact_delta": 4
          }
        }
      ]
    }
  }
}
```

### Questline Service

Create a service to manage questlines:

**File:** `backend/app/services/questline_service.py`

```python
import json
from pathlib import Path
from typing import Optional, Dict, List
from uuid import UUID

class QuestlineService:
    def __init__(self):
        questline_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "questlines.json"
        with open(questline_file) as f:
            self.questlines = json.load(f)
    
    def get_available_questlines(
        self,
        mentor_id: str,
        relationship_level: int
    ) -> List[Dict]:
        """Get questlines available for a mentor at current relationship level"""
        mentor_questlines = self.questlines.get(mentor_id, {})
        available = []
        
        for questline_id, questline in mentor_questlines.items():
            if questline.get("relationship_level_required", 1) <= relationship_level:
                available.append({
                    "id": questline_id,
                    "name": questline.get("name"),
                    "description": questline.get("description")
                })
        
        return available
    
    def get_next_beat(
        self,
        mentor_id: str,
        questline_id: str,
        completed_beats: List[str]
    ) -> Optional[Dict]:
        """Get the next beat in a questline"""
        questline = self.questlines.get(mentor_id, {}).get(questline_id)
        if not questline:
            return None
        
        for beat in questline.get("beats", []):
            beat_id = beat.get("id")
            if beat_id not in completed_beats:
                # Check if prerequisites met
                requires = beat.get("requires_choice")
                if requires and requires not in completed_beats:
                    continue
                return beat
        
        return None
```

---

## Relationship Progression Moments

### Progression Triggers

Add special moments when relationships level up:

**File:** `backend/data/narrative/progression_moments.json`

```json
{
  "level_1_to_2": {
    "marcus": {
      "context": "relationship_progression_student",
      "mentor_message_template": "I see you are beginning to understand. You are no longer just a visitor - you are a student seeking wisdom.",
      "relationship_impact": {
        "understanding_delta": 10,
        "trust_delta": 8,
        "impact_delta": 10
      },
      "unlocks": ["intermediate_teachings", "personal_stories"]
    },
    "kenji": {
      "context": "relationship_progression_student",
      "mentor_message_template": "The path opens. You walk it now, not just observe.",
      "relationship_impact": {
        "understanding_delta": 10,
        "trust_delta": 8,
        "impact_delta": 10
      }
    }
  },
  "level_2_to_3": {
    "marcus": {
      "context": "relationship_progression_friend",
      "mentor_message_template": "We have walked this path together. I see in you not just understanding, but the beginning of wisdom. You are a friend now, not just a student.",
      "relationship_impact": {
        "understanding_delta": 15,
        "trust_delta": 12,
        "impact_delta": 15
      },
      "unlocks": ["personal_stories", "philosophical_challenges", "cross_mentor_references"]
    }
  },
  "level_3_to_4": {
    "marcus": {
      "context": "relationship_progression_confidant",
      "mentor_message_template": "You have shown me your heart, and I trust you with mine. We are confidants now, sharing the deepest truths.",
      "relationship_impact": {
        "understanding_delta": 20,
        "trust_delta": 18,
        "impact_delta": 20
      },
      "unlocks": ["deepest_teachings", "synthesis_discussions", "legacy_conversations"]
    }
  }
}
```

### Integration in DialogueService

```python
# In DialogueService.respond() after relationship update
if level_changed:
    progression_moment = self._get_progression_moment(
        mentor_id, previous_level, new_level
    )
    if progression_moment:
        # Use special context for progression moment
        context = progression_moment.get("context", "continue")
        # Add progression message to dialogue
```

---

## Cross-Mentor Dialogue References

### Reference Templates

Create templates for cross-mentor references:

**File:** `backend/data/narrative/cross_mentor_references.json`

```json
{
  "marcus_about_kenji": {
    "relationship_level_required": 3,
    "templates": [
      "I hear you've been speaking with Kenji about impermanence. What do you think about the relationship between acceptance and non-attachment?",
      "Kenji's path is different from mine, yet we both seek peace. How do you reconcile these teachings?",
      "The monk speaks of emptiness, I speak of control. Both are true, yet they seem to conflict. What is your synthesis?"
    ],
    "context": "cross_mentor_discussion"
  },
  "kenji_about_marcus": {
    "relationship_level_required": 3,
    "templates": [
      "Marcus teaches control. But what is control when all is impermanent?",
      "The Stoic seeks to control judgment. The Buddhist seeks to release attachment. Where do you stand?",
      "You study with Marcus. Good. But remember: even control is impermanent."
    ],
    "context": "cross_mentor_discussion"
  },
  "sage_about_marcus": {
    "relationship_level_required": 3,
    "templates": [
      "Marcus tells you to accept what you cannot control. But I say: create what you can!",
      "The Stoic accepts fate. The existentialist creates meaning. Which path calls to you?",
      "You've learned acceptance from Marcus. Now learn creation from me. Both are needed."
    ],
    "context": "cross_mentor_discussion"
  }
}
```

### Usage in LLM Service

The cross-mentor context is already built into the system. Enhance it:

```python
# In DialogueService._build_cross_mentor_context()
def _build_cross_mentor_context(self, session_id, current_mentor_id):
    # ... existing code ...
    
    # Load reference templates
    ref_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "cross_mentor_references.json"
    with open(ref_file) as f:
        references = json.load(f)
    
    # Add specific references based on other mentors
    for relationship in other_mentors:
        ref_key = f"{current_mentor_id}_about_{relationship.mentor_id}"
        if ref_key in references:
            ref_data = references[ref_key]
            if relationship.relationship_level >= ref_data["relationship_level_required"]:
                # Add reference template to context
                summaries[relationship.mentor_id] += f"\nReference: {random.choice(ref_data['templates'])}"
```

---

## Choice Moments with Impact

### Significant Choice Definitions

Define choices that have major impact:

**File:** `backend/data/narrative/significant_choices.json`

```json
{
  "marcus": {
    "choices": [
      {
        "id": "marcus_control_choice",
        "context": "teaching_control",
        "choice_text_keywords": ["control", "accept", "fate"],
        "impact": {
          "relationship": {
            "understanding_delta": 10,
            "trust_delta": 8,
            "impact_delta": 10
          },
          "profile": {
            "stoicism": 10,
            "buddhism": -3,
            "existentialism": -2
          },
          "triggers": ["marcus_control_2"]
        }
      },
      {
        "id": "marcus_virtue_choice",
        "context": "teaching_virtue",
        "choice_text_keywords": ["virtue", "good", "right"],
        "impact": {
          "relationship": {
            "understanding_delta": 8,
            "trust_delta": 10,
            "impact_delta": 8
          },
          "profile": {
            "stoicism": 8
          }
        }
      }
    ]
  },
  "kenji": {
    "choices": [
      {
        "id": "kenji_attachment_choice",
        "context": "teaching_attachment",
        "choice_text_keywords": ["attachment", "let go", "release"],
        "impact": {
          "relationship": {
            "understanding_delta": 10,
            "trust_delta": 7,
            "impact_delta": 9
          },
          "profile": {
            "buddhism": 10,
            "stoicism": -2,
            "existentialism": -3
          }
        }
      }
    ]
  }
}
```

### Enhanced Choice Impact Service

```python
# In ChoiceImpactService
def calculate_relationship_impact(self, choice_text, mentor_id, relationship_level):
    # Load significant choices
    choices_file = Path(__file__).parent.parent.parent / "data" / "narrative" / "significant_choices.json"
    with open(choices_file) as f:
        significant_choices = json.load(f)
    
    mentor_choices = significant_choices.get(mentor_id, {}).get("choices", [])
    
    # Check if choice matches a significant choice
    for choice_def in mentor_choices:
        keywords = choice_def.get("choice_text_keywords", [])
        if any(keyword in choice_text.lower() for keyword in keywords):
            impact = choice_def.get("impact", {})
            return impact.get("relationship", {})
    
    # Fall back to default calculation
    return self._calculate_default_impact(choice_text, mentor_id, relationship_level)
```

---

## Content File Structure

### Recommended Directory Structure

```
backend/data/
├── mentors/
│   ├── marcus.json
│   ├── kenji.json
│   └── sage.json
├── narrative/
│   ├── introductions.json
│   ├── questlines.json
│   ├── progression_moments.json
│   ├── cross_mentor_references.json
│   └── significant_choices.json
└── dialogue_templates/
    ├── marcus_templates.json
    ├── kenji_templates.json
    └── sage_templates.json
```

---

## Best Practices

### 1. Context is Key

- Use descriptive context strings that guide LLM generation
- Context should include: relationship level, narrative moment, philosophical theme
- Example: `"teaching_control_level2"` vs `"continue"`

### 2. Balance Structure and Flexibility

- Define narrative beats (structure)
- Let LLM generate dialogue (flexibility)
- Use templates as guidance, not scripts

### 3. Relationship-Driven Content

- Content should unlock based on relationship level
- Progression moments should feel earned
- Higher levels = deeper, more personal content

### 4. Philosophical Consistency

- Each mentor's content must align with their philosophy
- Choices should reflect philosophical alignment
- Cross-mentor references should highlight philosophical differences

### 5. Player Agency

- Multiple valid paths through content
- Choices should have meaningful impact
- No "wrong" choices, only different philosophical paths

### 6. Content Testing

- Test with LLM to ensure quality
- Verify relationship progression triggers
- Check cross-mentor references work
- Validate choice impacts

---

## Quick Start: Adding Your First Questline

1. **Create the questline file:**
   ```bash
   touch backend/data/narrative/questlines.json
   ```

2. **Add a questline structure:**
   ```json
   {
     "marcus": {
       "questline_1": {
         "name": "Learning Control",
         "beats": [...]
       }
     }
   }
   ```

3. **Update DialogueService to check for questlines:**
   ```python
   # In start_dialogue() or respond()
   questline_service = QuestlineService()
   next_beat = questline_service.get_next_beat(mentor_id, questline_id, completed_beats)
   if next_beat:
       context = next_beat.get("context")
   ```

4. **Test the questline:**
   - Start dialogue with mentor
   - Make choices that progress questline
   - Verify relationship impacts

---

## Next Steps

1. Create the narrative data directory structure
2. Add introduction sequences for Kenji and Sage
3. Create 1-2 questlines per mentor
4. Add progression moments for each level transition
5. Create cross-mentor reference templates
6. Define significant choice moments

---

**Note:** This system allows content creators to add narrative structure while leveraging LLM generation for dynamic, contextual dialogue. The JSON files provide the framework; the LLM provides the content.

