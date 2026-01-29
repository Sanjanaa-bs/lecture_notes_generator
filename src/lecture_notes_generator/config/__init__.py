"""
Core configuration management for the lecture notes generator.
"""

import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "Lecture Notes Generator"
    version: str = "2.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    
    # File Processing
    max_file_size_mb: int = Field(default=50, env="MAX_FILE_SIZE_MB")
    allowed_file_extensions: List[str] = Field(
        default=[".txt", ".pdf", ".pptx", ".docx", ".jpg", ".jpeg", ".png"],
        env="ALLOWED_FILE_EXTENSIONS"
    )
    
    # Upload & Storage
    upload_dir: Path = Field(default=Path("uploads"), env="UPLOAD_DIR")
    temp_dir: Path = Field(default=Path("temp"), env="TEMP_DIR")
    
    # OCR Configuration
    tesseract_cmd: Optional[str] = Field(default=None, env="TESSERACT_CMD")
    tesseract_timeout: int = Field(default=30, env="TESSERACT_TIMEOUT")
    
    # Summarization
    default_summary_sentences: int = Field(default=5, env="DEFAULT_SUMMARY_SENTENCES")
    max_summary_sentences: int = Field(default=20, env="MAX_SUMMARY_SENTENCES")
    
    # AI Models
    transformers_cache_dir: Optional[Path] = Field(default=None, env="TRANSFORMERS_CACHE")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[Path] = Field(default=None, env="LOG_FILE")
    
    # Security
    secret_key: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @validator("upload_dir", "temp_dir", "transformers_cache_dir", pre=True)
    def create_directories(cls, v):
        """Create directories if they don't exist."""
        if v is None:
            return None
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @validator("allowed_file_extensions", pre=True)
    def parse_extensions(cls, v):
        """Parse file extensions from string or list."""
        if isinstance(v, str):
            return [ext.strip() for ext in v.split(",")]
        return v
    
    @validator("log_level")
    def validate_log_level(cls, v):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of: {valid_levels}")
        return v.upper()
    
    def is_file_allowed(self, file_path: str) -> bool:
        """Check if file extension is allowed."""
        return Path(file_path).suffix.lower() in self.allowed_file_extensions
    
    def get_max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024


# Global settings instance
settings = Settings()