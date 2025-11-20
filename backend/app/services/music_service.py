"""Music generation service using Hugging Face MusicGen model"""
import os
import asyncio
from pathlib import Path
from typing import Optional
import logging
from app.services.music_prompts import MUSIC_TRACK_PROMPTS, TRACK_NAMES

logger = logging.getLogger(__name__)

# Global model cache to avoid reloading
_model_cache: Optional[object] = None
_processor_cache: Optional[object] = None


def _load_model():
    """Load MusicGen model (cached globally)"""
    global _model_cache, _processor_cache
    
    if _model_cache is not None and _processor_cache is not None:
        return _model_cache, _processor_cache
    
    try:
        from transformers import MusicgenForConditionalGeneration, AutoProcessor
        import torch
        
        logger.info("Loading MusicGen model from Hugging Face (this may take a minute on first run)...")
        processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
        model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
        
        # Set to eval mode for inference
        model.eval()
        
        _processor_cache = processor
        _model_cache = model
        
        logger.info("MusicGen model loaded successfully")
        return model, processor
    except ImportError as e:
        logger.error(f"Missing dependencies for music generation: {e}")
        logger.error("Please install: pip install transformers scipy")
        raise
    except Exception as e:
        logger.error(f"Failed to load MusicGen model: {e}")
        raise


class MusicService:
    """Service for generating music tracks using AI"""
    
    def __init__(self, storage_dir: str = "music_storage"):
        """
        Initialize music service
        
        Args:
            storage_dir: Directory to store generated music files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    async def generate_track(
        self,
        session_id: str,
        track_name: str,
        prompt: str,
        duration_seconds: int = 6
    ) -> Optional[Path]:
        """
        Generate a single music track
        
        Args:
            session_id: Session ID for file organization
            track_name: Name of the track (used for filename)
            prompt: Text prompt for music generation
            duration_seconds: Duration of generated track (default: 6 seconds for looping)
        
        Returns:
            Path to generated file, or None if generation failed
        """
        try:
            # Run model loading and generation in executor to avoid blocking
            loop = asyncio.get_event_loop()
            file_path = await loop.run_in_executor(
                None,
                self._generate_track_sync,
                session_id,
                track_name,
                prompt,
                duration_seconds
            )
            return file_path
        except Exception as e:
            logger.error(f"Failed to generate track {track_name} for session {session_id}: {e}")
            return None
    
    def _generate_track_sync(
        self,
        session_id: str,
        track_name: str,
        prompt: str,
        duration_seconds: int
    ) -> Optional[Path]:
        """Synchronous music generation (runs in executor)"""
        try:
            import torch
            import scipy.io.wavfile as wavfile
            import numpy as np
            
            # Load model
            model, processor = _load_model()
            
            # Create session directory
            session_dir = self.storage_dir / session_id
            session_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate music
            logger.info(f"Generating {track_name} for session {session_id}...")
            inputs = processor(
                text=[prompt],
                padding=True,
                return_tensors="pt",
            )
            
            # Generate audio (this is CPU/GPU intensive)
            with torch.no_grad():
                audio_values = model.generate(**inputs, max_new_tokens=int(duration_seconds * 50))
            
            # Get sampling rate
            sampling_rate = model.config.audio_encoder.sampling_rate
            
            # Convert to numpy
            audio_values = audio_values[0, 0].cpu().numpy()
            
            # Normalize to [-1, 1] range if needed
            if audio_values.max() > 1.0 or audio_values.min() < -1.0:
                audio_values = audio_values / np.abs(audio_values).max()
            
            # Convert to int16
            audio_int16 = (audio_values * 32767).astype('int16')
            
            # Save as WAV
            output_file = session_dir / f"{track_name}.wav"
            wavfile.write(str(output_file), sampling_rate, audio_int16)
            
            logger.info(f"Generated {track_name} saved to {output_file}")
            return output_file
            
        except Exception as e:
            logger.error(f"Error generating track {track_name}: {e}", exc_info=True)
            return None
    
    async def generate_session_music(self, session_id: str) -> dict[str, bool]:
        """
        Generate all 11 music tracks for a session
        
        Args:
            session_id: Session ID
        
        Returns:
            Dictionary mapping track names to generation success status
        """
        logger.info(f"Starting music generation for session {session_id}")
        
        results = {}
        
        # Generate all tracks
        for track_name in TRACK_NAMES:
            prompt = MUSIC_TRACK_PROMPTS.get(track_name, "")
            if not prompt:
                logger.warning(f"No prompt found for track {track_name}")
                results[track_name] = False
                continue
            
            # Generate track (with small delay between tracks to avoid overwhelming system)
            success = await self.generate_track(
                session_id=session_id,
                track_name=track_name,
                prompt=prompt,
                duration_seconds=6  # 6 seconds for seamless looping
            )
            
            results[track_name] = success is not None
            
            # Small delay between tracks
            await asyncio.sleep(0.5)
        
        successful = sum(1 for v in results.values() if v)
        logger.info(f"Music generation complete for session {session_id}: {successful}/{len(TRACK_NAMES)} tracks generated")
        
        return results
    
    def get_track_path(self, session_id: str, track_name: str) -> Path:
        """Get the expected path for a track (doesn't check if it exists)"""
        return self.storage_dir / session_id / f"{track_name}.wav"
    
    def track_exists(self, session_id: str, track_name: str) -> bool:
        """Check if a track file exists"""
        return self.get_track_path(session_id, track_name).exists()

