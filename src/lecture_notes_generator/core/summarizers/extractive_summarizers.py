"""
Extractive summarization algorithms.
"""

import re
import time
from typing import List, Dict, Any
import numpy as np
from collections import defaultdict

try:
    from sumy.parsers.plaintext import PlaintextParser
    from sumy.nlp.tokenizers import Tokenizer
    from sumy.summarizers.lsa import LsaSummarizer as SumyLSA
    from sumy.summarizers.text_rank import TextRank as SumyTextRank
    SUMY_AVAILABLE = True
except ImportError:
    SUMY_AVAILABLE = False

try:
    import nltk
    from nltk.tokenize import sent_tokenize, word_tokenize
    from nltk.corpus import stopwords
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

from .base_summarizer import BaseSummarizer
from ..exceptions import SummarizationError, ModelLoadError


class LSASummarizer(BaseSummarizer):
    """
    Latent Semantic Analysis (LSA) based extractive summarizer.
    """
    
    def __init__(self):
        super().__init__("LSA")
        self.summarizer = None
    
    def is_available(self) -> bool:
        return SUMY_AVAILABLE
    
    def get_requirements(self) -> List[str]:
        return ["sumy", "nltk"]
    
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize text using LSA algorithm.
        
        Args:
            text: Input text to summarize
            num_sentences: Target number of sentences
            **kwargs: Additional parameters (language, etc.)
            
        Returns:
            Dictionary with summary and metadata
        """
        self._validate_input(text, num_sentences)
        
        if not self.is_available():
            raise ModelLoadError("Sumy library is not available for LSA summarization")
        
        start_time = time.time()
        
        try:
            # Download required NLTK data
            language = kwargs.get('language', 'english')
            
            # Create parser and summarizer
            parser = PlaintextParser.from_string(text, Tokenizer(language))
            self.summarizer = SumyLSA()
            
            # Generate summary
            summary_sentences = self.summarizer(parser.document, num_sentences)
            summary = " ".join(str(sentence) for sentence in summary_sentences)
            
            # Calculate metrics
            self.processing_time = time.time() - start_time
            compression_ratio = self._calculate_compression_ratio(text, summary)
            
            self.last_result = {
                'summary': summary,
                'num_sentences': len(summary_sentences),
                'compression_ratio': compression_ratio,
                'reading_time_original': self._calculate_reading_time(text),
                'reading_time_summary': self._calculate_reading_time(summary)
            }
            
            return {
                'summary': summary,
                'algorithm': self.name,
                'type': 'extractive',
                'num_sentences': len(summary_sentences),
                'metadata': self.last_result
            }
            
        except Exception as e:
            raise SummarizationError(f"LSA summarization failed: {str(e)}")


class TextRankSummarizer(BaseSummarizer):
    """
    TextRank algorithm based extractive summarizer.
    Can use either Sumy's implementation or a custom sklearn implementation.
    """
    
    def __init__(self, use_sklearn: bool = False):
        super().__init__("TextRank")
        self.use_sklearn = use_sklearn and SKLEARN_AVAILABLE
        self.summarizer = None
    
    def is_available(self) -> bool:
        return SUMY_AVAILABLE or (self.use_sklearn and SKLEARN_AVAILABLE)
    
    def get_requirements(self) -> List[str]:
        if self.use_sklearn:
            return ["nltk", "scikit-learn"]
        return ["sumy", "nltk"]
    
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize text using TextRank algorithm.
        """
        self._validate_input(text, num_sentences)
        
        start_time = time.time()
        
        try:
            if self.use_sklearn:
                result = self._summarize_sklearn(text, num_sentences, **kwargs)
            else:
                result = self._summarize_sumy(text, num_sentences, **kwargs)
            
            self.processing_time = time.time() - start_time
            self.last_result = result['metadata']
            
            return result
            
        except Exception as e:
            raise SummarizationError(f"TextRank summarization failed: {str(e)}")
    
    def _summarize_sumy(self, text: str, num_sentences: int, **kwargs) -> Dict[str, Any]:
        """Use Sumy's TextRank implementation."""
        language = kwargs.get('language', 'english')
        
        parser = PlaintextParser.from_string(text, Tokenizer(language))
        self.summarizer = SumyTextRank()
        
        summary_sentences = self.summarizer(parser.document, num_sentences)
        summary = " ".join(str(sentence) for sentence in summary_sentences)
        
        compression_ratio = self._calculate_compression_ratio(text, summary)
        
        metadata = {
            'summary': summary,
            'num_sentences': len(summary_sentences),
            'compression_ratio': compression_ratio,
            'reading_time_original': self._calculate_reading_time(text),
            'reading_time_summary': self._calculate_reading_time(summary),
            'implementation': 'sumy'
        }
        
        return {
            'summary': summary,
            'algorithm': self.name,
            'type': 'extractive',
            'num_sentences': len(summary_sentences),
            'metadata': metadata
        }
    
    def _summarize_sklearn(self, text: str, num_sentences: int, **kwargs) -> Dict[str, Any]:
        """Custom TextRank implementation using sklearn."""
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
        
        # Split into sentences
        sentences = sent_tokenize(text)
        if len(sentences) <= num_sentences:
            return {
                'summary': text,
                'algorithm': self.name,
                'type': 'extractive',
                'num_sentences': len(sentences),
                'metadata': {'implementation': 'sklearn', 'no_summary_needed': True}
            }
        
        # Create sentence embeddings using TF-IDF
        try:
            stop_words = list(set(stopwords.words('english')))
        except:
            stop_words = []
        
        vectorizer = TfidfVectorizer(stop_words=stop_words, max_features=1000)
        sentence_vectors = vectorizer.fit_transform(sentences)
        
        # Calculate similarity matrix
        similarity_matrix = cosine_similarity(sentence_vectors)
        
        # Apply PageRank-like algorithm
        sentence_scores = self._textrank_scores(similarity_matrix)
        
        # Select top sentences
        top_indices = np.argsort(sentence_scores)[-num_sentences:][::-1]
        top_indices = sorted(top_indices)  # Maintain original order
        
        summary_sentences = [sentences[i] for i in top_indices]
        summary = " ".join(summary_sentences)
        
        compression_ratio = self._calculate_compression_ratio(text, summary)
        
        metadata = {
            'summary': summary,
            'num_sentences': len(summary_sentences),
            'compression_ratio': compression_ratio,
            'reading_time_original': self._calculate_reading_time(text),
            'reading_time_summary': self._calculate_reading_time(summary),
            'implementation': 'sklearn_custom',
            'sentence_scores': sentence_scores.tolist()
        }
        
        return {
            'summary': summary,
            'algorithm': self.name,
            'type': 'extractive',
            'num_sentences': len(summary_sentences),
            'metadata': metadata
        }
    
    def _textrank_scores(self, similarity_matrix: np.ndarray, damping: float = 0.85, 
                        max_iter: int = 100, tolerance: float = 1e-6) -> np.ndarray:
        """Calculate TextRank scores using PageRank algorithm."""
        n = similarity_matrix.shape[0]
        
        # Normalize similarity matrix
        row_sums = similarity_matrix.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1  # Avoid division by zero
        transition_matrix = similarity_matrix / row_sums
        
        # Initialize scores
        scores = np.ones(n) / n
        
        for _ in range(max_iter):
            new_scores = (1 - damping) / n + damping * transition_matrix.T @ scores
            
            if np.abs(new_scores - scores).sum() < tolerance:
                break
                
            scores = new_scores
        
        return scores