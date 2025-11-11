import json
import os
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.dependencies import get_current_user
from app.models.user import User
from typing import List, Optional, Dict

router = APIRouter(prefix="/mentors", tags=["mentors"])


class MentorListItem(BaseModel):
    id: str
    name: str
    philosophy: str
    title: str
    description: str
    available: bool = True


class MentorDetailResponse(BaseModel):
    id: str
    name: str
    philosophy: str
    title: str
    description: str
    traits: List[str]
    core_beliefs: List[str]
    speech_patterns: Dict
    personality: Optional[Dict] = None


class MentorsListResponse(BaseModel):
    mentors: List[MentorListItem]


def load_mentor_data(mentor_id: str) -> Optional[dict]:
    """Load mentor data from JSON file"""
    # Get the path to the data directory
    # __file__ is at backend/app/api/v1/mentors.py
    # We need to go up 4 levels to get to backend/
    current_dir = Path(__file__).parent.parent.parent.parent
    mentor_file = current_dir / "data" / "mentors" / f"{mentor_id}.json"
    
    if not mentor_file.exists():
        return None
    
    try:
        with open(mentor_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


def get_available_mentors() -> List[str]:
    """Get list of available mentor IDs"""
    # Get the path to the data directory
    # __file__ is at backend/app/api/v1/mentors.py
    # We need to go up 4 levels to get to backend/
    current_dir = Path(__file__).parent.parent.parent.parent
    mentors_dir = current_dir / "data" / "mentors"
    
    if not mentors_dir.exists():
        return []
    
    mentors = []
    for file in mentors_dir.glob("*.json"):
        mentor_id = file.stem
        mentors.append(mentor_id)
    
    return sorted(mentors)


@router.get("", response_model=MentorsListResponse)
async def get_mentors(
    current_user: User = Depends(get_current_user)
):
    """Get list of available mentors"""
    mentor_ids = get_available_mentors()
    mentors = []
    
    for mentor_id in mentor_ids:
        mentor_data = load_mentor_data(mentor_id)
        if mentor_data:
            mentors.append({
                "id": mentor_data.get("id", mentor_id),
                "name": mentor_data.get("name", mentor_id),
                "philosophy": mentor_data.get("philosophy", "unknown"),
                "title": mentor_data.get("title", ""),
                "description": mentor_data.get("description", ""),
                "available": True
            })
    
    return {"mentors": mentors}


@router.get("/{mentor_id}", response_model=MentorDetailResponse)
async def get_mentor(
    mentor_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed information about a specific mentor"""
    mentor_data = load_mentor_data(mentor_id)
    
    if not mentor_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor not found"
        )
    
    # Validate mentor_id matches the data
    if mentor_data.get("id") != mentor_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid mentor_id"
        )
    
    return {
        "id": mentor_data.get("id", mentor_id),
        "name": mentor_data.get("name", mentor_id),
        "philosophy": mentor_data.get("philosophy", "unknown"),
        "title": mentor_data.get("title", ""),
        "description": mentor_data.get("description", ""),
        "traits": mentor_data.get("traits", []),
        "core_beliefs": mentor_data.get("core_beliefs", []),
        "speech_patterns": mentor_data.get("speech_patterns", {}),
        "personality": mentor_data.get("personality")
    }

