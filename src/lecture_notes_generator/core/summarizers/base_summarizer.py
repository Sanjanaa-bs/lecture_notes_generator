"""
Base class for all summarizers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import time
import logging


class BaseSummarizer(ABC):
    """
    Abstract base class for all text summarization algorithms.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")
        self.processing_time = 0.0
        self.last_result = None
    
    @abstractmethod
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize the given text.
        
        Args:
            text: Input text to summarize
            num_sentences: Target number of sentences in summary
            **kwargs: Additional algorithm-specific parameters
            
        Returns:
            Dictionary containing summary and metadata
        """
        pass
    
    def is_available(self) -> bool:
        """
        Check if the summarizer is available and properly configured.
        
        Returns:
            True if available, False otherwise
        """
        return True
    
    def get_requirements(self) -> List[str]:
        """
        Get list of required libraries for this summarizer.
        
        Returns:
            List of library names
        """
        return []
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get metadata about the last summarization operation.
        
        Returns:
            Dictionary with metadata
        """
        return {
            'summarizer': self.name,
            'processing_time_seconds': self.processing_time,
            'last_result': self.last_result
        }
    
    def _validate_input(self, text: str, num_sentences: int) -> None:
        """Validate input parameters."""
        if not text or not isinstance(text, str):
            raise ValueError("Text must be a non-empty string")
        
        if not text.strip():
            raise ValueError("Text cannot be empty or only whitespace")
        
        if not isinstance(num_sentences, int) or num_sentences <= 0:
            raise ValueError("num_sentences must be a positive integer")
        
        # Check if text has enough content
        sentences = self._split_into_sentences(text)
        if len(sentences) < num_sentences:
            self.logger.warning(
                f"Text has only {len(sentences)} sentences, "
                f"but requested {num_sentences} in summary"
            )
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting - can be overridden by subclasses
        import re
        sentences = re.split(r'[.!?]+(?:\s+|$)', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _calculate_reading_time(self, text: str) -> int:
        """Calculate estimated reading time in minutes."""
        words = len(text.split())
        return max(1, round(words / 200))  # 200 words per minute
    
    def _calculate_compression_ratio(self, original_text: str, summary: str) -> float:
        """Calculate compression ratio."""
        return len(summary) / len(original_text) if original_text else 0