"""Transcription service using Faster Whisper."""
import os
import time
import logging
from typing import Optional, List, Tuple, AsyncGenerator
from pathlib import Path
from faster_whisper import WhisperModel
from app.config import settings


logger = logging.getLogger(__name__)


class TranscriptionService:
    """Service for audio transcription using Faster Whisper."""
    
    def __init__(self):
        """Initialize the transcription service."""
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {settings.model_size}")
            self.model = WhisperModel(
                settings.model_size,
                device=settings.device,
                compute_type=settings.compute_type
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def _build_initial_prompt(
        self,
        prompt: Optional[str] = None,
        context: Optional[str] = None,
        acronyms: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Build initial prompt from components.
        
        Args:
            prompt: Custom prompt
            context: Business context
            acronyms: List of acronyms and specific terms
            
        Returns:
            Formatted prompt string or None
        """
        parts = []
        
        if prompt:
            parts.append(prompt)
        
        if context:
            parts.append(f"Context: {context}")
        
        if acronyms and len(acronyms) > 0:
            acronym_str = ", ".join(acronyms)
            parts.append(f"Important terms: {acronym_str}")
        
        return " | ".join(parts) if parts else None
    
    async def transcribe(
        self,
        audio_path: str,
        prompt: Optional[str] = None,
        context: Optional[str] = None,
        acronyms: Optional[List[str]] = None,
        language: Optional[str] = None
    ) -> Tuple[str, dict]:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            prompt: Custom prompt for transcription
            context: Business context
            acronyms: List of acronyms and terms
            language: Language code
            
        Returns:
            Tuple of (transcription text, metadata dict)
        """
        if not self.model:
            raise RuntimeError("Whisper model not loaded")
        
        start_time = time.time()
        
        # Build initial prompt
        initial_prompt = self._build_initial_prompt(prompt, context, acronyms)
        
        # Transcription options
        transcribe_options = {
            "beam_size": 5,
            "best_of": 5,
            "temperature": 0.0,
        }
        
        if language:
            transcribe_options["language"] = language
        
        if initial_prompt:
            transcribe_options["initial_prompt"] = initial_prompt
        
        logger.info(f"Starting transcription of: {audio_path}")
        
        # Perform transcription
        segments, info = self.model.transcribe(audio_path, **transcribe_options)
        
        # Collect all segments
        transcription_text = ""
        for segment in segments:
            transcription_text += segment.text + " "
        
        transcription_text = transcription_text.strip()
        
        processing_time = time.time() - start_time
        
        metadata = {
            "language": info.language,
            "language_probability": info.language_probability,
            "duration": info.duration,
            "processing_time": processing_time,
            "model": settings.model_size
        }
        
        logger.info(
            f"Transcription completed in {processing_time:.2f}s "
            f"(audio duration: {info.duration:.2f}s)"
        )
        
        return transcription_text, metadata
    
    async def transcribe_with_progress(
        self,
        audio_path: str,
        prompt: Optional[str] = None,
        context: Optional[str] = None,
        acronyms: Optional[List[str]] = None,
        language: Optional[str] = None
    ) -> AsyncGenerator[dict, None]:
        """
        Transcribe audio file with progress updates.
        
        Args:
            audio_path: Path to audio file
            prompt: Custom prompt
            context: Business context
            acronyms: List of acronyms
            language: Language code
            
        Yields:
            Progress updates and final result
        """
        if not self.model:
            raise RuntimeError("Whisper model not loaded")
        
        start_time = time.time()
        
        # Build initial prompt
        initial_prompt = self._build_initial_prompt(prompt, context, acronyms)
        
        # Send initial progress
        yield {
            "event": "progress",
            "data": {"status": "processing", "progress": 0, "message": "Starting transcription"}
        }
        
        # Transcription options
        transcribe_options = {
            "beam_size": 5,
            "best_of": 5,
            "temperature": 0.0,
        }
        
        if language:
            transcribe_options["language"] = language
        
        if initial_prompt:
            transcribe_options["initial_prompt"] = initial_prompt
        
        logger.info(f"Starting transcription with progress: {audio_path}")
        
        # Perform transcription
        segments, info = self.model.transcribe(audio_path, **transcribe_options)
        
        # Collect segments with progress updates
        transcription_text = ""
        total_duration = info.duration if hasattr(info, 'duration') else 0
        segment_count = 0
        
        for segment in segments:
            transcription_text += segment.text + " "
            segment_count += 1
            
            # Calculate progress based on segment end time
            if total_duration > 0:
                progress = min(int((segment.end / total_duration) * 90), 90)
            else:
                progress = min(segment_count * 10, 90)
            
            # Send progress update every few segments
            if segment_count % 5 == 0:
                yield {
                    "event": "progress",
                    "data": {
                        "status": "processing",
                        "progress": progress,
                        "message": f"Transcribing segment {segment_count}"
                    }
                }
        
        transcription_text = transcription_text.strip()
        processing_time = time.time() - start_time
        
        # Send final result
        yield {
            "event": "complete",
            "data": {
                "status": "success",
                "transcription": transcription_text,
                "language": info.language,
                "duration": info.duration,
                "processing_time": processing_time,
                "model": settings.model_size,
                "confidence": info.language_probability
            }
        }
        
        logger.info(f"Transcription with progress completed in {processing_time:.2f}s")


# Global transcription service instance
transcription_service = TranscriptionService()
