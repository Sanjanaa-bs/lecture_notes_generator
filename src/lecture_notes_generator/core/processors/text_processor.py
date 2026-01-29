"""
Text processing utilities for lecture notes generation.
"""

import re
from typing import List, Optional, Dict, Any
from pathlib import Path
from ...config.settings import settings
from ..exceptions import TextExtractionError


class TextProcessor:
    """Processes and cleans extracted text for better summarization."""
    
    def __init__(self):
        self.min_text_length = 50  # Minimum characters for meaningful text
        
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove non-printable characters except common punctuation
        text = re.sub(r'[^\x20-\x7E\n\r\t]', '', text)
        
        # Fix common OCR errors
        text = self._fix_ocr_errors(text)
        
        # Normalize quotes and dashes
        text = self._normalize_punctuation(text)
        
        # Remove excessive punctuation
        text = re.sub(r'[.]{3,}', '...', text)  # Normalize ellipsis
        text = re.sub(r'[!]{2,}', '!', text)   # Remove excessive exclamation
        text = re.sub(r'[?]{2,}', '?', text)    # Remove excessive question marks
        
        return text.strip()
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using basic punctuation rules.
        
        Args:
            text: Text to split into sentences
            
        Returns:
            List of sentences
        """
        if not text:
            return []
        
        # Use NLTK if available, otherwise basic splitting
        try:
            import nltk
            if not nltk.data.find('tokenizers/punkt'):
                nltk.download('punkt', quiet=True)
            
            from nltk.tokenize import sent_tokenize
            sentences = sent_tokenize(text)
        except ImportError:
            # Fallback to basic sentence splitting
            sentences = re.split(r'[.!?]+(?:\s+|$)', text)
        
        # Clean and filter sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) >= self.min_text_length:
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def extract_key_terms(self, text: str, max_terms: int = 20) -> List[Dict[str, Any]]:
        """
        Extract key terms and concepts from text using simple frequency analysis.
        
        Args:
            text: Text to analyze
            max_terms: Maximum number of terms to return
            
        Returns:
            List of dictionaries with term and frequency
        """
        if not text:
            return []
        
        # Convert to lowercase and split into words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        # Filter out common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you',
            'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
        
        # Count word frequencies
        word_freq = {}
        for word in words:
            if len(word) > 2 and word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency and return top terms
        sorted_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {'term': term, 'frequency': freq}
            for term, freq in sorted_terms[:max_terms]
        ]
    
    def get_text_statistics(self, text: str) -> Dict[str, Any]:
        """
        Get basic statistics about the text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with text statistics
        """
        if not text:
            return {
                'char_count': 0,
                'word_count': 0,
                'sentence_count': 0,
                'avg_sentence_length': 0,
                'reading_time_minutes': 0
            }
        
        # Basic counts
        char_count = len(text)
        words = re.findall(r'\b\w+\b', text)
        word_count = len(words)
        sentences = self.extract_sentences(text)
        sentence_count = len(sentences)
        
        # Average sentence length
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        # Estimated reading time (200 words per minute)
        reading_time_minutes = max(1, round(word_count / 200))
        
        return {
            'char_count': char_count,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'avg_sentence_length': round(avg_sentence_length, 1),
            'reading_time_minutes': reading_time_minutes
        }
    
    def validate_text_quality(self, text: str) -> Dict[str, Any]:
        """
        Validate the quality of extracted text.
        
        Args:
            text: Text to validate
            
        Returns:
            Dictionary with quality metrics and recommendations
        """
        if not text:
            return {
                'is_valid': False,
                'issues': ['Empty text'],
                'recommendations': ['Check if file contains readable text']
            }
        
        issues = []
        recommendations = []
        
        # Check length
        if len(text) < 100:
            issues.append('Text is very short')
            recommendations.append('Check if file extraction was successful')
        
        # Check for meaningful content
        words = re.findall(r'[a-zA-Z]{3,}', text)
        if len(words) < 20:
            issues.append('Very few meaningful words detected')
            recommendations.append('File may be corrupted or contain mostly images')
        
        # Check for common OCR errors
        ocr_error_indicators = ['|', 'l', '1']  # Common confusion
        error_count = sum(text.count(char) for char in ocr_error_indicators)
        if error_count > len(text) * 0.1:  # More than 10% error indicators
            issues.append('High number of potential OCR errors detected')
            recommendations.append('Consider using a different OCR engine or image preprocessing')
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues,
            'recommendations': recommendations,
            'confidence': max(0, 1 - len(issues) * 0.2)
        }
    
    def _fix_ocr_errors(self, text: str) -> str:
        """Fix common OCR errors."""
        # Common OCR substitutions
        ocorrections = {
            'l|': 'h',
            '|0': 'd',
            'cl': 'd',
            'rn': 'm',
            'vv': 'w',
            '1i': 'li',
        }
        
        for old, new in ocorrections.items():
            text = text.replace(old, new)
        
        return text
    
    def _normalize_punctuation(self, text: str) -> str:
        """Normalize quotes and dashes."""
        # Normalize quotes
        text = re.sub(r'["""]', '"', text)
        text = re.sub(r'['']', "'", text)
        
        # Normalize dashes
        text = re.sub(r'[–—]', '-', text)
        
        return text