"""
Unit tests for SpeechToText API.
Run with: pytest tests/
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

from app.main import app
from app.config import settings


# Test client
client = TestClient(app)

# Mock token
TEST_TOKEN = "test-token-123"


@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    with patch('app.auth.settings') as mock:
        mock.api_token = TEST_TOKEN
        yield mock


@pytest.fixture
def mock_transcription_service():
    """Mock transcription service."""
    with patch('app.main.transcription_service') as mock:
        mock.transcribe.return_value = (
            "This is a test transcription.",
            {
                "language": "en",
                "language_probability": 0.95,
                "duration": 10.5,
                "processing_time": 2.3,
                "model": "medium"
            }
        )
        yield mock


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model" in data
    assert "version" in data


def test_transcribe_without_auth():
    """Test transcription without authentication."""
    response = client.post("/transcribe")
    assert response.status_code == 403  # No auth header


def test_transcribe_invalid_token(mock_settings):
    """Test transcription with invalid token."""
    headers = {"Authorization": "Bearer wrong-token"}
    response = client.post("/transcribe", headers=headers)
    assert response.status_code == 401


def test_transcribe_no_file(mock_settings):
    """Test transcription without file."""
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    response = client.post("/transcribe", headers=headers)
    assert response.status_code == 422  # Validation error


def test_transcribe_success(mock_settings, mock_transcription_service, tmp_path):
    """Test successful transcription."""
    # Create a mock audio file
    audio_file = tmp_path / "test.wav"
    audio_file.write_bytes(b"fake audio data")
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    files = {"audio_file": ("test.wav", open(audio_file, "rb"), "audio/wav")}
    
    response = client.post("/transcribe", headers=headers, files=files)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "transcription" in data
    assert data["language"] == "en"
    assert data["model"] == "medium"


def test_transcribe_with_prompt(mock_settings, mock_transcription_service, tmp_path):
    """Test transcription with custom prompt."""
    audio_file = tmp_path / "test.mp3"
    audio_file.write_bytes(b"fake audio data")
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    files = {"audio_file": ("test.mp3", open(audio_file, "rb"), "audio/mp3")}
    data = {
        "prompt": "Medical transcription",
        "context": "Cardiology consultation",
        "acronyms": json.dumps(["ECG", "MRI"]),
        "language": "en"
    }
    
    response = client.post("/transcribe", headers=headers, files=files, data=data)
    
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "success"


def test_transcribe_invalid_file_format(mock_settings, tmp_path):
    """Test transcription with invalid file format."""
    audio_file = tmp_path / "test.txt"
    audio_file.write_text("not an audio file")
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    files = {"audio_file": ("test.txt", open(audio_file, "rb"), "text/plain")}
    
    response = client.post("/transcribe", headers=headers, files=files)
    
    assert response.status_code == 415  # Unsupported media type


def test_transcribe_invalid_acronyms(mock_settings, tmp_path):
    """Test transcription with invalid acronyms format."""
    audio_file = tmp_path / "test.wav"
    audio_file.write_bytes(b"fake audio data")
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    files = {"audio_file": ("test.wav", open(audio_file, "rb"), "audio/wav")}
    data = {"acronyms": "not a json array"}
    
    response = client.post("/transcribe", headers=headers, files=files, data=data)
    
    assert response.status_code == 400  # Bad request


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
