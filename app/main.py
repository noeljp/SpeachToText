"""Main FastAPI application for SpeechToText API."""
import os
import json
import logging
from pathlib import Path
from typing import Optional, List
import time
import uuid

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends, status
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.auth import verify_token
from app.models import (
    TranscriptionResponse,
    HealthResponse,
    ErrorResponse
)
from app.transcription import transcription_service


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for converting audio files (WAV, MP3) to text using Faster Whisper"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns the service status, loaded model, and API version.
    """
    return HealthResponse(
        status="healthy",
        model=settings.model_size,
        version=settings.app_version
    )


@app.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        400: {"model": ErrorResponse, "description": "Bad Request"},
        413: {"model": ErrorResponse, "description": "File Too Large"},
        415: {"model": ErrorResponse, "description": "Unsupported Media Type"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    },
    tags=["Transcription"]
)
async def transcribe_audio(
    audio_file: UploadFile = File(..., description="Audio file (WAV or MP3)"),
    prompt: Optional[str] = Form(None, description="Initialization prompt"),
    context: Optional[str] = Form(None, description="Business context"),
    acronyms: Optional[str] = Form(None, description="JSON array of acronyms"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'fr', 'en')"),
    token: str = Depends(verify_token)
):
    """
    Transcribe an audio file to text.
    
    Upload an audio file (WAV or MP3) and receive a text transcription.
    You can provide optional parameters to improve transcription accuracy:
    - prompt: Custom prompt to guide the transcription
    - context: Business context for better understanding
    - acronyms: List of acronyms and specific terms (JSON array as string)
    - language: Language code for the audio
    
    The audio file is automatically deleted after transcription.
    """
    file_path = None
    
    try:
        # Validate file extension
        file_ext = Path(audio_file.filename).suffix.lower()
        if file_ext not in settings.allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"Unsupported file format. Allowed: {', '.join(settings.allowed_extensions)}"
            )
        
        # Parse acronyms if provided
        acronyms_list = None
        if acronyms:
            try:
                acronyms_list = json.loads(acronyms)
                if not isinstance(acronyms_list, list):
                    raise ValueError("Acronyms must be a JSON array")
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid acronyms format: {str(e)}"
                )
        
        # Save uploaded file temporarily
        file_id = str(uuid.uuid4())
        file_path = os.path.join(settings.audio_temp_dir, f"{file_id}{file_ext}")
        
        logger.info(f"Saving uploaded file: {audio_file.filename} -> {file_path}")
        
        # Write file in chunks
        with open(file_path, "wb") as f:
            chunk_size = 1024 * 1024  # 1MB chunks
            total_size = 0
            
            while chunk := await audio_file.read(chunk_size):
                total_size += len(chunk)
                
                # Check file size limit
                if total_size > settings.max_file_size:
                    os.remove(file_path)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File too large. Maximum size: {settings.max_file_size / (1024*1024)}MB"
                    )
                
                f.write(chunk)
        
        logger.info(f"File saved successfully: {total_size} bytes")
        
        # Perform transcription
        transcription_text, metadata = await transcription_service.transcribe(
            audio_path=file_path,
            prompt=prompt,
            context=context,
            acronyms=acronyms_list,
            language=language
        )
        
        # Build response
        response = TranscriptionResponse(
            status="success",
            transcription=transcription_text,
            language=metadata["language"],
            duration=metadata["duration"],
            processing_time=metadata["processing_time"],
            model=metadata["model"],
            confidence=metadata.get("language_probability")
        )
        
        logger.info("Transcription successful")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(e)}"
        )
    finally:
        # Clean up: delete the audio file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Deleted temporary file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to delete temporary file: {e}")


@app.post(
    "/transcribe/stream",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        400: {"model": ErrorResponse, "description": "Bad Request"},
    },
    tags=["Transcription"]
)
async def transcribe_audio_stream(
    audio_file: UploadFile = File(..., description="Audio file (WAV or MP3)"),
    prompt: Optional[str] = Form(None, description="Initialization prompt"),
    context: Optional[str] = Form(None, description="Business context"),
    acronyms: Optional[str] = Form(None, description="JSON array of acronyms"),
    language: Optional[str] = Form(None, description="Language code"),
    token: str = Depends(verify_token)
):
    """
    Transcribe an audio file with real-time progress updates (Server-Sent Events).
    
    This endpoint returns a stream of progress updates followed by the final transcription.
    The response uses Server-Sent Events (SSE) format.
    """
    file_path = None
    
    async def event_generator():
        nonlocal file_path
        
        try:
            # Validate file extension
            file_ext = Path(audio_file.filename).suffix.lower()
            if file_ext not in settings.allowed_extensions:
                yield f"event: error\ndata: {json.dumps({'error': 'Unsupported file format'})}\n\n"
                return
            
            # Parse acronyms
            acronyms_list = None
            if acronyms:
                try:
                    acronyms_list = json.loads(acronyms)
                except Exception:
                    yield f"event: error\ndata: {json.dumps({'error': 'Invalid acronyms format'})}\n\n"
                    return
            
            # Save file
            file_id = str(uuid.uuid4())
            file_path = os.path.join(settings.audio_temp_dir, f"{file_id}{file_ext}")
            
            with open(file_path, "wb") as f:
                while chunk := await audio_file.read(1024 * 1024):
                    f.write(chunk)
            
            # Stream transcription with progress
            async for update in transcription_service.transcribe_with_progress(
                audio_path=file_path,
                prompt=prompt,
                context=context,
                acronyms=acronyms_list,
                language=language
            ):
                event = update.get("event", "progress")
                data = update.get("data", {})
                yield f"event: {event}\ndata: {json.dumps(data)}\n\n"
            
        except Exception as e:
            logger.error(f"Streaming transcription error: {str(e)}", exc_info=True)
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
        finally:
            # Clean up
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    logger.error(f"Failed to delete file: {e}")
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
        log_level=settings.log_level.lower()
    )
