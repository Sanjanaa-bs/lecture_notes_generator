"""
Tests for the TextProcessor class.
"""

import pytest
from lecture_notes_generator.core.processors.text_processor import TextProcessor
from lecture_notes_generator.core.exceptions import TextExtractionError


class TestTextProcessor:
    """Test cases for TextProcessor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = TextProcessor()
    
    def test_clean_text_basic(self):
        """Test basic text cleaning."""
        dirty_text = "  This   is a  test\n\nwith   multiple   spaces  \t and \n newlines!  "
        cleaned = self.processor.clean_text(dirty_text)
        
        assert cleaned == "This is a test with multiple spaces and newlines!"
    
    def test_clean_text_empty(self):
        """Test cleaning empty text."""
        assert self.processor.clean_text("") == ""
        assert self.processor.clean_text(None) == ""
    
    def test_clean_text_ocr_errors(self):
        """Test OCR error correction."""
        text_with_errors = "This has l| and |0 and cl errors"
        cleaned = self.processor.clean_text(text_with_errors)
        
        # Should correct some OCR errors
        assert "errors" in cleaned
    
    def test_extract_sentences_basic(self, sample_text):
        """Test basic sentence extraction."""
        sentences = self.processor.extract_sentences(sample_text)
        
        assert len(sentences) > 0
        assert all(isinstance(s, str) for s in sentences)
        assert all(len(s.strip()) > 0 for s in sentences)
    
    def test_extract_sentences_empty(self):
        """Test sentence extraction with empty text."""
        assert self.processor.extract_sentences("") == []
        assert self.processor.extract_sentences(None) == []
    
    def test_extract_key_terms(self, sample_text):
        """Test key term extraction."""
        terms = self.processor.extract_key_terms(sample_text)
        
        assert len(terms) > 0
        assert all('term' in t and 'frequency' in t for t in terms)
        assert all(t['frequency'] > 0 for t in terms)
        
        # Check that machine learning appears as a key term
        term_strings = [t['term'] for t in terms]
        assert 'machine' in term_strings or 'learning' in term_strings
    
    def test_get_text_statistics(self, sample_text):
        """Test text statistics calculation."""
        stats = self.processor.get_text_statistics(sample_text)
        
        required_keys = ['char_count', 'word_count', 'sentence_count', 
                        'avg_sentence_length', 'reading_time_minutes']
        
        for key in required_keys:
            assert key in stats
            assert stats[key] >= 0
        
        assert stats['word_count'] > 0
        assert stats['sentence_count'] > 0
        assert stats['reading_time_minutes'] >= 1
    
    def test_get_text_statistics_empty(self):
        """Test statistics with empty text."""
        stats = self.processor.get_text_statistics("")
        
        assert stats['char_count'] == 0
        assert stats['word_count'] == 0
        assert stats['sentence_count'] == 0
        assert stats['reading_time_minutes'] == 0
    
    def test_validate_text_quality_good(self, sample_text):
        """Test text quality validation with good text."""
        quality = self.processor.validate_text_quality(sample_text)
        
        assert quality['is_valid'] is True
        assert quality['confidence'] > 0.5
    
    def test_validate_text_quality_poor(self):
        """Test text quality validation with poor text."""
        poor_text = "a b c d e f"
        quality = self.processor.validate_text_quality(poor_text)
        
        assert quality['is_valid'] is False
        assert len(quality['issues']) > 0
        assert len(quality['recommendations']) > 0
    
    def test_validate_text_quality_empty(self):
        """Test text quality validation with empty text."""
        quality = self.processor.validate_text_quality("")
        
        assert quality['is_valid'] is False
        assert 'Empty text' in quality['issues']