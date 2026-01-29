"""
Factory class for creating and managing summarizer instances.
"""

from typing import Dict, List, Optional, Any, Union
import logging

from .base_summarizer import BaseSummarizer
from .extractive_summarizers import LSASummarizer, TextRankSummarizer
from .abstractive_summarizers import BARTSummarizer, T5Summarizer, OpenAISummarizer
from ..exceptions import ConfigurationError, ModelLoadError


class SummarizerFactory:
    """
    Factory class for creating and managing different summarizers.
    Provides smart algorithm selection based on input characteristics.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._summarizers: Dict[str, BaseSummarizer] = {}
        self._initialize_summarizers()
    
    def _initialize_summarizers(self) -> None:
        """Initialize all available summarizers."""
        # Extractive summarizers
        self._summarizers['lsa'] = LSASummarizer()
        self._summarizers['textrank'] = TextRankSummarizer(use_sklearn=True)
        
        # Abstractive summarizers
        self._summarizers['bart'] = BARTSummarizer()
        self._summarizers['t5'] = T5Summarizer()
        self._summarizers['openai'] = OpenAISummarizer()
    
    def get_summarizer(self, algorithm: str, **kwargs) -> BaseSummarizer:
        """
        Get a specific summarizer by name.
        
        Args:
            algorithm: Name of the algorithm (lsa, textrank, bart, t5, openai)
            **kwargs: Algorithm-specific parameters
            
        Returns:
            Summarizer instance
        """
        algorithm = algorithm.lower()
        
        if algorithm not in self._summarizers:
            available = list(self._summarizers.keys())
            raise ConfigurationError(
                f"Unknown summarizer: {algorithm}. "
                f"Available: {available}"
            )
        
        summarizer = self._summarizers[algorithm]
        
        if not summarizer.is_available():
            missing_libs = summarizer.get_requirements()
            raise ModelLoadError(
                f"Summarizer '{algorithm}' is not available. "
                f"Missing requirements: {missing_libs}"
            )
        
        # Update summarizer configuration if needed
        if hasattr(summarizer, 'model_name') and 'model_name' in kwargs:
            summarizer.model_name = kwargs['model_name']
        
        return summarizer
    
    def get_available_summarizers(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all available summarizers.
        
        Returns:
            Dictionary mapping summarizer names to their info
        """
        info = {}
        
        for name, summarizer in self._summarizers.items():
            info[name] = {
                'name': summarizer.name,
                'type': 'extractive' if hasattr(summarizer, '_summarize_sumy') or hasattr(summarizer, '_summarize_sklearn') else 'abstractive',
                'available': summarizer.is_available(),
                'requirements': summarizer.get_requirements(),
                'description': self._get_summarizer_description(name)
            }
        
        return info
    
    def recommend_summarizer(self, text: str, preference: Optional[str] = None, 
                           text_length: Optional[int] = None, 
                           quality_requirement: str = 'balanced') -> str:
        """
        Recommend the best summarizer based on text characteristics and preferences.
        
        Args:
            text: Input text to analyze
            preference: User preference ('extractive', 'abstractive', 'fast', 'accurate')
            text_length: Length of text (if known)
            quality_requirement: 'fast', 'balanced', or 'high_quality'
            
        Returns:
            Recommended summarizer name
        """
        if text_length is None:
            text_length = len(text.split())
        
        available = [name for name, summarizer in self._summarizers.items() 
                    if summarizer.is_available()]
        
        if not available:
            raise ModelLoadError("No summarizers are available")
        
        # Apply user preference
        if preference:
            preference = preference.lower()
            if preference in available:
                return preference
            
            # Try to find matching type
            if preference == 'extractive':
                extractive = [s for s in available if s in ['lsa', 'textrank']]
                if extractive:
                    return extractive[0]
            elif preference == 'abstractive':
                abstractive = [s for s in available if s in ['bart', 't5', 'openai']]
                if abstractive:
                    return abstractive[0]
        
        # Smart recommendation based on text characteristics
        if quality_requirement == 'fast':
            # For speed, prefer extractive methods
            if 'lsa' in available:
                return 'lsa'
            elif 'textrank' in available:
                return 'textrank'
        
        elif quality_requirement == 'high_quality':
            # For quality, prefer abstractive methods
            if 'openai' in available:
                return 'openai'
            elif 'bart' in available:
                return 'bart'
            elif 't5' in available:
                return 't5'
        
        # Balanced approach - default
        if text_length < 100:  # Short text
            if 't5' in available:
                return 't5'
            elif 'bart' in available:
                return 'bart'
        elif text_length < 500:  # Medium text
            if 'bart' in available:
                return 'bart'
            elif 'textrank' in available:
                return 'textrank'
        else:  # Long text
            if 'bart' in available:
                return 'bart'
            elif 'lsa' in available:
                return 'lsa'
        
        # Fallback to first available
        return available[0]
    
    def create_smart_summarizer(self, text: str, num_sentences: int = 5, 
                               **kwargs) -> Dict[str, Any]:
        """
        Create and run the best summarizer for the given text.
        
        Args:
            text: Text to summarize
            num_sentences: Target number of sentences
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with summary and metadata
        """
        # Get recommendation
        algorithm = self.recommend_summarizer(
            text, 
            preference=kwargs.get('preference'),
            text_length=kwargs.get('text_length'),
            quality_requirement=kwargs.get('quality_requirement', 'balanced')
        )
        
        # Get summarizer
        summarizer = self.get_summarizer(algorithm)
        
        # Run summarization
        result = summarizer.summarize(text, num_sentences, **kwargs)
        
        # Add recommendation info
        result['metadata']['recommended_algorithm'] = algorithm
        result['metadata']['recommendation_reason'] = self._get_recommendation_reason(
            algorithm, text, **kwargs
        )
        
        return result
    
    def compare_summarizers(self, text: str, algorithms: Optional[List[str]] = None,
                          num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Compare multiple summarizers on the same text.
        
        Args:
            text: Text to summarize
            algorithms: List of algorithms to compare (None = all available)
            num_sentences: Target number of sentences
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with comparison results
        """
        if algorithms is None:
            algorithms = [name for name, s in self._summarizers.items() 
                         if s.is_available()]
        
        results = {}
        
        for algorithm in algorithms:
            try:
                summarizer = self.get_summarizer(algorithm)
                result = summarizer.summarize(text, num_sentences, **kwargs)
                results[algorithm] = result
            except Exception as e:
                self.logger.error(f"Failed to run {algorithm} summarizer: {e}")
                results[algorithm] = {'error': str(e)}
        
        return {
            'input_text_length': len(text.split()),
            'target_sentences': num_sentences,
            'results': results
        }
    
    def _get_summarizer_description(self, name: str) -> str:
        """Get description for a summarizer."""
        descriptions = {
            'lsa': "Latent Semantic Analysis - Fast extractive summarization using SVD",
            'textrank': "TextRank - Graph-based extractive summarization",
            'bart': "BART - Transformer-based abstractive summarization (Facebook)",
            't5': "T5 - Text-to-Text transformer for abstractive summarization (Google)",
            'openai': "OpenAI GPT - State-of-the-art abstractive summarization"
        }
        return descriptions.get(name, "Unknown summarizer")
    
    def _get_recommendation_reason(self, algorithm: str, text: str, **kwargs) -> str:
        """Get explanation for algorithm recommendation."""
        text_length = len(text.split())
        quality = kwargs.get('quality_requirement', 'balanced')
        
        reasons = {
            'lsa': f"Fast and efficient for {text_length}-word text",
            'textrank': "Good balance of speed and quality for this content",
            'bart': f"Optimal for {quality} quality on this {text_length}-word text",
            't5': "Well-suited for educational content summarization",
            'openai': "Highest quality summarization available"
        }
        
        return reasons.get(algorithm, "Recommended based on text characteristics")
    
    def cleanup_models(self) -> None:
        """Clean up loaded models to free memory."""
        for summarizer in self._summarizers.values():
            if hasattr(summarizer, 'model') and summarizer.model is not None:
                del summarizer.model
                summarizer.model = None
                summarizer.tokenizer = None
        
        if hasattr(self, '_summarizers'):
            self._summarizers.clear()
        
        # Clear GPU cache if available
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except ImportError:
            pass