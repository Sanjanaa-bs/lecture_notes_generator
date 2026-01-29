"""
Custom exceptions for the lecture notes generator.
"""

from typing import Optional, Any, Dict


class LectureNotesError(Exception):
    """Base exception for all lecture notes generator errors."""
    
    def __init__(self, message: str, error_code: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
    
    def __str__(self) -> str:
        return self.message


class ValidationError(LectureNotesError):
    """Raised when input validation fails."""
    pass


class FileProcessingError(LectureNotesError):
    """Raised when file processing fails."""
    pass


class SummarizationError(LectureNotesError):
    """Raised when summarization fails."""
    pass


class ConfigurationError(LectureNotesError):
    """Raised when configuration is invalid."""
    pass


class UnsupportedFileTypeError(ValidationError):
    """Raised when an unsupported file type is provided."""
    pass


class FileSizeError(ValidationError):
    """Raised when file size exceeds limits."""
    pass


class OCRError(FileProcessingError):
    """Raised when OCR processing fails."""
    pass


class TextExtractionError(FileProcessingError):
    """Raised when text extraction from files fails."""
    pass


class ModelLoadError(LectureNotesError):
    """Raised when AI model loading fails."""
    pass