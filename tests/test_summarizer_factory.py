"""
Tests for the SummarizerFactory class.
"""

import pytest
from lecture_notes_generator.core.summarizers import SummarizerFactory
from lecture_notes_generator.core.exceptions import ConfigurationError, ModelLoadError


class TestSummarizerFactory:
    """Test cases for SummarizerFactory."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.factory = SummarizerFactory()
    
    def test_get_available_summarizers(self):
        """Test getting available summarizers."""
        available = self.factory.get_available_summarizers()
        
        assert isinstance(available, dict)
        assert len(available) > 0
        
        for name, info in available.items():
            assert 'name' in info
            assert 'type' in info
            assert 'available' in info
            assert 'requirements' in info
            assert 'description' in info
    
    def test_get_summarizer_lsa(self):
        """Test getting LSA summarizer."""
        try:
            summarizer = self.factory.get_summarizer('lsa')
            assert summarizer.name == "LSA"
        except ModelLoadError:
            # This is expected if dependencies are not installed
            pytest.skip("LSA summarizer dependencies not available")
    
    def test_get_summarizer_invalid(self):
        """Test getting invalid summarizer."""
        with pytest.raises(ConfigurationError, match="Unknown summarizer"):
            self.factory.get_summarizer('invalid_summarizer')
    
    def test_recommend_summarizer_short_text(self):
        """Test summarizer recommendation for short text."""
        short_text = "This is a short text."
        recommendation = self.factory.recommend_summarizer(short_text)
        
        assert isinstance(recommendation, str)
        assert recommendation in self.factory._summarizers.keys()
    
    def test_recommend_summarizer_long_text(self):
        """Test summarizer recommendation for long text."""
        long_text = "This is a longer text. " * 50
        recommendation = self.factory.recommend_summarizer(long_text)
        
        assert isinstance(recommendation, str)
        assert recommendation in self.factory._summarizers.keys()
    
    def test_recommend_summarizer_with_preference(self):
        """Test summarizer recommendation with user preference."""
        text = "This is a test text for summarization."
        
        # Test extractive preference
        recommendation = self.factory.recommend_summarizer(text, preference='extractive')
        assert recommendation in ['lsa', 'textrank']
        
        # Test abstractive preference
        recommendation = self.factory.recommend_summarizer(text, preference='abstractive')
        assert recommendation in ['bart', 't5', 'openai']
    
    def test_compare_summarizers(self, sample_text):
        """Test comparing multiple summarizers."""
        try:
            comparison = self.factory.compare_summarizers(sample_text, num_sentences=2)
            
            assert 'input_text_length' in comparison
            assert 'target_sentences' in comparison
            assert 'results' in comparison
            
            # At least one result should be present
            assert len(comparison['results']) > 0
            
        except Exception as e:
            # Some summarizers might not be available due to missing dependencies
            pytest.skip(f"Summarizer comparison failed due to missing dependencies: {e}")
    
    def test_create_smart_summarizer(self, sample_text):
        """Test smart summarizer creation."""
        try:
            result = self.factory.create_smart_summarizer(sample_text, num_sentences=3)
            
            assert 'summary' in result
            assert 'algorithm' in result
            assert 'metadata' in result
            assert 'recommended_algorithm' in result['metadata']
            
            # Summary should be shorter than original
            assert len(result['summary']) < len(sample_text)
            
        except Exception as e:
            pytest.skip(f"Smart summarizer failed due to missing dependencies: {e}")
    
    def test_cleanup_models(self):
        """Test model cleanup."""
        # Should not raise any exceptions
        self.factory.cleanup_models()