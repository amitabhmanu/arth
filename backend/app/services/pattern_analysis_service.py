from typing import Optional, Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories.pattern_analysis_repo import PatternAnalysisRepository
from app.database.repositories.choice_repo import ChoiceRepository
from uuid import UUID
from datetime import datetime, timedelta
from collections import defaultdict


class PatternAnalysisService:
    def __init__(
        self,
        pattern_repo: PatternAnalysisRepository,
        choice_repo: ChoiceRepository
    ):
        self.pattern_repo = pattern_repo
        self.choice_repo = choice_repo
    
    async def analyze_patterns(
        self,
        session_id: UUID,
        pattern_type: str = "philosophical"
    ) -> Dict[str, Any]:
        """Analyze patterns for a session"""
        # Get choice history
        choices = await self.choice_repo.get_by_session(session_id, limit=100)
        
        if not choices:
            return {
                "pattern_type": pattern_type,
                "pattern_data": {},
                "visualization_data": {}
            }
        
        # Analyze based on pattern type
        if pattern_type == "philosophical":
            pattern_data, visualization_data = await self._analyze_philosophical_patterns(choices)
        elif pattern_type == "choice":
            pattern_data, visualization_data = await self._analyze_choice_patterns(choices)
        elif pattern_type == "temporal":
            pattern_data, visualization_data = await self._analyze_temporal_patterns(choices)
        else:
            pattern_data = {}
            visualization_data = {}
        
        # Save or update analysis
        analysis = await self.pattern_repo.create_or_update_analysis(
            session_id=session_id,
            pattern_type=pattern_type,
            pattern_data=pattern_data,
            visualization_data=visualization_data
        )
        
        return {
            "id": str(analysis.id),
            "pattern_type": analysis.pattern_type,
            "pattern_data": analysis.pattern_data,
            "visualization_data": analysis.visualization_data,
            "analyzed_at": analysis.analyzed_at.isoformat() if analysis.analyzed_at else None
        }
    
    async def get_patterns(
        self,
        session_id: UUID,
        pattern_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get pattern analyses for a session"""
        if pattern_type:
            analysis = await self.pattern_repo.get_analysis(session_id, pattern_type)
            if not analysis:
                return {
                    "patterns": []
                }
            
            return {
                "patterns": [
                    {
                        "id": str(analysis.id),
                        "pattern_type": analysis.pattern_type,
                        "pattern_data": analysis.pattern_data,
                        "visualization_data": analysis.visualization_data,
                        "analyzed_at": analysis.analyzed_at.isoformat() if analysis.analyzed_at else None
                    }
                ]
            }
        else:
            analyses = await self.pattern_repo.get_all_analyses(session_id)
            return {
                "patterns": [
                    {
                        "id": str(analysis.id),
                        "pattern_type": analysis.pattern_type,
                        "pattern_data": analysis.pattern_data,
                        "visualization_data": analysis.visualization_data,
                        "analyzed_at": analysis.analyzed_at.isoformat() if analysis.analyzed_at else None
                    }
                    for analysis in analyses
                ]
            }
    
    async def _analyze_philosophical_patterns(
        self,
        choices: List[Any]
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Analyze philosophical alignment patterns"""
        # Count choices by context (mentor)
        mentor_counts = defaultdict(int)
        for choice in choices:
            if choice.context:
                # Extract mentor from context (e.g., "dialogue_with_marcus" -> "marcus")
                parts = choice.context.split("_")
                if len(parts) >= 3:
                    mentor = parts[-1]  # Last part is usually mentor
                    mentor_counts[mentor] += 1
        
        # Calculate alignment scores (simplified)
        total_choices = len(choices)
        alignment_scores = {
            mentor: (count / total_choices) * 100 if total_choices > 0 else 0
            for mentor, count in mentor_counts.items()
        }
        
        pattern_data = {
            "mentor_distribution": dict(mentor_counts),
            "alignment_scores": alignment_scores,
            "total_choices": total_choices
        }
        
        # Create visualization data (time series)
        visualization_data = {
            "type": "line",
            "data": {
                "labels": [choice.created_at.strftime("%Y-%m-%d") if choice.created_at else "" for choice in choices[:20]],
                "datasets": [
                    {
                        "label": mentor,
                        "data": [1 if choice.context and mentor in choice.context else 0 for choice in choices[:20]]
                    }
                    for mentor in mentor_counts.keys()
                ]
            }
        }
        
        return pattern_data, visualization_data
    
    async def _analyze_choice_patterns(
        self,
        choices: List[Any]
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Analyze choice patterns"""
        choice_type_counts = defaultdict(int)
        for choice in choices:
            choice_type_counts[choice.choice_type] += 1
        
        pattern_data = {
            "choice_type_distribution": dict(choice_type_counts),
            "total_choices": len(choices)
        }
        
        visualization_data = {
            "type": "bar",
            "data": {
                "labels": list(choice_type_counts.keys()),
                "datasets": [
                    {
                        "label": "Count",
                        "data": list(choice_type_counts.values())
                    }
                ]
            }
        }
        
        return pattern_data, visualization_data
    
    async def _analyze_temporal_patterns(
        self,
        choices: List[Any]
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Analyze temporal patterns"""
        # Group choices by date
        daily_counts = defaultdict(int)
        for choice in choices:
            if choice.created_at:
                date_key = choice.created_at.date().isoformat()
                daily_counts[date_key] += 1
        
        pattern_data = {
            "daily_distribution": dict(daily_counts),
            "total_days": len(daily_counts),
            "average_per_day": sum(daily_counts.values()) / len(daily_counts) if daily_counts else 0
        }
        
        # Sort by date for visualization
        sorted_dates = sorted(daily_counts.keys())
        visualization_data = {
            "type": "line",
            "data": {
                "labels": sorted_dates,
                "datasets": [
                    {
                        "label": "Choices per Day",
                        "data": [daily_counts[date] for date in sorted_dates]
                    }
                ]
            }
        }
        
        return pattern_data, visualization_data

