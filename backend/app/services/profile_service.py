from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.profile_repo import ProfileRepository
from app.models.profile import PhilosophicalProfile
from typing import Dict, Optional
from uuid import UUID


class ProfileService:
    def __init__(self, session: AsyncSession):
        self.profile_repo = ProfileRepository(session)
    
    async def get_profile(self, session_id: UUID) -> Optional[PhilosophicalProfile]:
        """Get philosophical profile for a session"""
        return await self.profile_repo.get_by_session(session_id)
    
    async def analyze_choice(
        self,
        session_id: UUID,
        choice_text: str,
        choice_type: str,
        context: str,
        mentor_id: str
    ) -> Dict:
        """Analyze a choice and update philosophical profile"""
        # Get current profile
        profile = await self.get_profile(session_id)
        if not profile:
            profile = await self.profile_repo.create(session_id)
        
        # Analyze choice for philosophical alignment
        alignment_changes = self._analyze_alignment(choice_text, mentor_id)
        
        # Detect patterns
        pattern = self._detect_pattern(choice_text, mentor_id)
        
        # Update profile
        updated_scores = profile.alignment_scores.copy() if profile.alignment_scores else {}
        for tradition, delta in alignment_changes.items():
            current = updated_scores.get(tradition, 0)
            updated_scores[tradition] = max(0, min(100, current + delta))
        
        # Update choice patterns
        choice_patterns = profile.choice_patterns.copy() if profile.choice_patterns else []
        pattern_found = False
        for p in choice_patterns:
            if p.get("pattern") == pattern:
                p["frequency"] = p.get("frequency", 0) + 1
                pattern_found = True
                break
        
        if not pattern_found and pattern:
            choice_patterns.append({
                "pattern": pattern,
                "frequency": 1,
                "traditions": [self._get_tradition_for_mentor(mentor_id)]
            })
        
        # Calculate dominant traditions
        dominant = sorted(
            updated_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # Update database
        await self.profile_repo.update(
            profile.id,
            {
                "alignment_scores": updated_scores,
                "choice_patterns": choice_patterns,
                "dominant_traditions": [{"tradition": t, "score": s} for t, s in dominant]
            }
        )
        
        return {
            "alignment_changes": alignment_changes,
            "pattern_detected": pattern,
            "updated_scores": updated_scores
        }
    
    def _analyze_alignment(self, choice_text: str, mentor_id: str) -> Dict[str, int]:
        """Analyze choice text and return alignment deltas"""
        tradition = self._get_tradition_for_mentor(mentor_id)
        
        # Simple keyword-based analysis (can be enhanced with LLM)
        alignment_deltas = {}
        
        # Stoic keywords
        if tradition == "stoicism":
            if any(word in choice_text.lower() for word in ["control", "virtue", "accept", "fate"]):
                alignment_deltas["stoicism"] = 5
                alignment_deltas["buddhism"] = -2  # Slight decrease in others
                alignment_deltas["existentialism"] = -1
            else:
                alignment_deltas["stoicism"] = 0
        
        # Buddhist keywords
        elif tradition == "buddhism":
            if any(word in choice_text.lower() for word in ["impermanence", "attachment", "mindfulness", "emptiness"]):
                alignment_deltas["buddhism"] = 5
                alignment_deltas["stoicism"] = -2
                alignment_deltas["existentialism"] = -1
            else:
                alignment_deltas["buddhism"] = 0
        
        # Existentialist keywords
        elif tradition == "existentialism":
            if any(word in choice_text.lower() for word in ["meaning", "create", "freedom", "authentic"]):
                alignment_deltas["existentialism"] = 5
                alignment_deltas["stoicism"] = -1
                alignment_deltas["buddhism"] = -1
            else:
                alignment_deltas["existentialism"] = 0
        
        # Confucian keywords (for future use)
        elif tradition == "confucianism":
            if any(word in choice_text.lower() for word in ["duty", "harmony", "ritual", "filial"]):
                alignment_deltas["confucianism"] = 5
                alignment_deltas["stoicism"] = -1
                alignment_deltas["buddhism"] = -1
            else:
                alignment_deltas["confucianism"] = 0
        
        else:
            alignment_deltas[tradition] = 0
        
        return alignment_deltas
    
    def _detect_pattern(self, choice_text: str, mentor_id: str) -> Optional[str]:
        """Detect choice patterns"""
        text_lower = choice_text.lower()
        
        if "control" in text_lower:
            return "focus_on_control"
        elif "accept" in text_lower or "impermanence" in text_lower:
            return "accept_impermanence"
        elif "create" in text_lower or "meaning" in text_lower:
            return "create_meaning"
        elif "duty" in text_lower or "harmony" in text_lower:
            return "focus_on_duty"
        
        return None
    
    def _get_tradition_for_mentor(self, mentor_id: str) -> str:
        """Map mentor ID to philosophical tradition"""
        mapping = {
            "marcus": "stoicism",
            "kenji": "buddhism",
            "sage": "existentialism",
            "lin": "confucianism"
        }
        return mapping.get(mentor_id, "unknown")

