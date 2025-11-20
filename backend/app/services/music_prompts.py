"""Music generation prompts for ARTH game tracks"""

# Track prompts mapped to their file names
MUSIC_TRACK_PROMPTS = {
    "menu-theme": (
        "calm, ambient background music with soft piano and gentle strings, "
        "suitable for a peaceful menu screen, contemplative and welcoming"
    ),
    "mountain-monasteries": (
        "serene, meditative ambient track with soft bells, minimal instrumentation, "
        "peaceful Zen atmosphere suitable for Buddhist temple meditation"
    ),
    "coastal-cities": (
        "structured, traditional background track with subtle harbor sounds and "
        "organized rhythm, suitable for a bustling but orderly trade city"
    ),
    "open-grasslands": (
        "minimalist, expansive ambient track with open spaces and contemplative atmosphere, "
        "suitable for vast plains and existential reflection"
    ),
    "desert-communities": (
        "warm, communal ambient music with subtle percussion and storytelling elements, "
        "suitable for desert oases and community gatherings"
    ),
    "forest-sanctuaries": (
        "natural, flowing ambient track with organic sounds, water and nature elements, "
        "suitable for Taoist forest sanctuaries"
    ),
    "ancient-libraries": (
        "scholarly, reverent ambient music, quiet and contemplative, "
        "suitable for ancient libraries and study"
    ),
    "dialogue-theme": (
        "subtle background music, non-intrusive, "
        "suitable for philosophical dialogue and conversation"
    ),
    "reflection-theme": (
        "very calm, meditative ambient track, introspective and peaceful, "
        "suitable for journal writing and reflection"
    ),
    "synthesis-theme": (
        "thoughtful, building ambient music, contemplative with rising elements, "
        "suitable for synthesis and integration moments"
    ),
    "crisis-theme": (
        "tense, dramatic ambient track with urgency but not overwhelming, "
        "suitable for crisis and conflict moments"
    ),
}

# Track names in order (for consistent generation)
TRACK_NAMES = [
    "menu-theme",
    "mountain-monasteries",
    "coastal-cities",
    "open-grasslands",
    "desert-communities",
    "forest-sanctuaries",
    "ancient-libraries",
    "dialogue-theme",
    "reflection-theme",
    "synthesis-theme",
    "crisis-theme",
]


def get_prompt(track_name: str) -> str:
    """Get the prompt for a specific track"""
    return MUSIC_TRACK_PROMPTS.get(track_name, "")


def get_all_tracks() -> list[str]:
    """Get list of all track names"""
    return TRACK_NAMES.copy()

