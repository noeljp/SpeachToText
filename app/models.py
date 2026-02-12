"""Data models for the API."""
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class TranscriptionRequest(BaseModel):
    """Request model for transcription."""
    prompt: Optional[str] = Field(None, description="Initialization prompt to guide transcription")
    context: Optional[str] = Field(None, description="Business context")
    acronyms: Optional[List[str]] = Field(None, description="List of acronyms and specific terms")
    language: Optional[str] = Field(None, description="Language code (e.g., 'fr', 'en')")


class TranscriptionResponse(BaseModel):
    """Response model for transcription."""
    status: str = Field(description="Status of the transcription")
    transcription: str = Field(description="Full transcription text")
    language: str = Field(description="Detected or specified language")
    duration: float = Field(description="Audio duration in seconds")
    processing_time: float = Field(description="Processing time in seconds")
    model: str = Field(description="Model used for transcription")
    confidence: Optional[float] = Field(None, description="Confidence score")


class ProgressUpdate(BaseModel):
    """Progress update model for streaming."""
    status: str = Field(description="Current status")
    progress: int = Field(description="Progress percentage (0-100)")
    message: Optional[str] = Field(None, description="Optional progress message")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(description="Service status")
    model: str = Field(description="Whisper model loaded")
    version: str = Field(description="API version")


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str = Field(description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
