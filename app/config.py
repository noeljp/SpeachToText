"""Configuration management for SpeechToText API."""
import os
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field
import yaml


class Settings(BaseSettings):
    """Application settings."""
    
    # API Configuration
    app_name: str = "SpeechToText API"
    app_version: str = "1.0.0"
    port: int = Field(default=3020, env="PORT")
    host: str = Field(default="0.0.0.0", env="HOST")
    
    # Authentication
    api_token: str = Field(default="", env="API_TOKEN")
    
    # Whisper Model Configuration
    model_size: str = Field(default="medium", env="MODEL_SIZE")  # medium or large
    device: str = Field(default="cpu", env="DEVICE")  # cpu or cuda
    compute_type: str = Field(default="int8", env="COMPUTE_TYPE")
    
    # File Upload Configuration
    max_file_size: int = Field(default=100 * 1024 * 1024, env="MAX_FILE_SIZE")  # 100MB
    allowed_extensions: List[str] = [".wav", ".mp3"]
    audio_temp_dir: str = Field(default="/tmp/audio", env="AUDIO_TEMP_DIR")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def load_config() -> Settings:
    """Load configuration from environment and config files."""
    settings = Settings()
    
    # Try to load from YAML config file if exists
    config_path = os.getenv("CONFIG_FILE", "config/config.yaml")
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            config_data = yaml.safe_load(f)
            if config_data:
                for key, value in config_data.items():
                    if hasattr(settings, key):
                        setattr(settings, key, value)
    
    # Create temp directory if it doesn't exist
    os.makedirs(settings.audio_temp_dir, exist_ok=True)
    
    return settings


# Global settings instance
settings = load_config()
