"""Background task system for async operations"""
import asyncio
import logging
from app.services.music_service import MusicService

logger = logging.getLogger(__name__)

# Global music service instance
_music_service: MusicService | None = None


def get_music_service() -> MusicService:
    """Get or create music service instance"""
    global _music_service
    if _music_service is None:
        _music_service = MusicService()
    return _music_service


async def generate_session_music_task(session_id: str):
    """
    Background task to generate music for a session
    
    This runs asynchronously and doesn't block the main request.
    Errors are logged but don't propagate. If generation fails, the frontend
    will gracefully fall back to default static music files.
    
    Args:
        session_id: Session ID to generate music for
    """
    try:
        logger.info(f"Background task: Starting music generation for session {session_id}")
        music_service = get_music_service()
        
        # Check if music already exists (avoid regenerating)
        from app.services.music_prompts import TRACK_NAMES
        all_exist = all(
            music_service.track_exists(session_id, track_name)
            for track_name in TRACK_NAMES
        )
        
        if all_exist:
            logger.info(f"Music already exists for session {session_id}, skipping generation")
            return
        
        results = await music_service.generate_session_music(session_id)
        
        successful = sum(1 for v in results.values() if v)
        failed = [name for name, success in results.items() if not success]
        
        logger.info(
            f"Background task complete: Generated {successful}/{len(results)} tracks "
            f"for session {session_id}"
        )
        
        if failed:
            logger.warning(
                f"Some tracks failed to generate for session {session_id}: {failed}"
            )
    except ImportError as e:
        logger.error(
            f"Music generation dependencies not available for session {session_id}: {e}. "
            f"Please install: pip install transformers scipy"
        )
    except Exception as e:
        logger.error(
            f"Background task failed: Error generating music for session {session_id}: {e}",
            exc_info=True
        )


def trigger_music_generation(session_id: str):
    """
    Trigger music generation in the background
    
    This creates a background task that runs independently.
    The session creation endpoint returns immediately without waiting.
    
    Args:
        session_id: Session ID to generate music for
    """
    # Create background task
    task = asyncio.create_task(generate_session_music_task(session_id))
    
    # Add done callback for error logging
    def on_done(task: asyncio.Task):
        try:
            task.result()  # This will raise if task had an exception
        except Exception as e:
            logger.error(f"Music generation task failed for session {session_id}: {e}")
    
    task.add_done_callback(on_done)
    
    logger.info(f"Triggered background music generation for session {session_id}")

