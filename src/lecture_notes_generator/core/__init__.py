"""
Core package for the lecture notes generator.
"""

from .exceptions import *
from .validators import FileValidator
from .processors import TextProcessor, FileProcessor
from .summarizers import SummarizerFactory

__all__ = [
    "FileValidator",
    "TextProcessor", 
    "FileProcessor",
    "SummarizerFactory",
    # Exceptions
    "LectureNotesError",
    "ValidationError", 
    "FileProcessingError",
    "SummarizationError",
    "ConfigurationError",
    "UnsupportedFileTypeError",
    "FileSizeError",
    "OCRError",
    "TextExtractionError",
    "ModelLoadError"
]