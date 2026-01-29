"""
Abstractive summarization algorithms using transformer models.
"""

import time
from typing import List, Dict, Any, Optional
import logging

try:
    from transformers import (
        AutoTokenizer, AutoModelForSeq2SeqLM, pipeline,
        BartForConditionalGeneration, BartTokenizer,
        T5ForConditionalGeneration, T5Tokenizer
    )
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

import time
from .base_summarizer import BaseSummarizer
from ..exceptions import SummarizationError, ModelLoadError
from ...config.settings import settings


class BARTSummarizer(BaseSummarizer):
    """
    BART (Bidirectional and Auto-Regressive Transformers) summarizer.
    """
    
    def __init__(self, model_name: str = "facebook/bart-large-cnn"):
        super().__init__("BART")
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    def is_available(self) -> bool:
        return TRANSFORMERS_AVAILABLE
    
    def get_requirements(self) -> List[str]:
        return ["transformers", "torch"]
    
    def _load_model(self) -> None:
        """Load the BART model and tokenizer."""
        if self.model is not None:
            return
        
        try:
            self.logger.info(f"Loading BART model: {self.model_name}")
            self.tokenizer = BartTokenizer.from_pretrained(
                self.model_name,
                cache_dir=settings.transformers_cache_dir
            )
            self.model = BartForConditionalGeneration.from_pretrained(
                self.model_name,
                cache_dir=settings.transformers_cache_dir
            ).to(self.device)
            self.logger.info("BART model loaded successfully")
        except Exception as e:
            raise ModelLoadError(f"Failed to load BART model: {str(e)}")
    
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize text using BART model.
        
        Args:
            text: Input text to summarize
            num_sentences: Target number of sentences (used to determine max_length)
            **kwargs: Additional parameters (max_length, min_length, etc.)
            
        Returns:
            Dictionary with summary and metadata
        """
        self._validate_input(text, num_sentences)
        
        if not self.is_available():
            raise ModelLoadError("Transformers library is not available")
        
        start_time = time.time()
        self._load_model()
        
        try:
            # Prepare inputs
            inputs = self.tokenizer.encode(
                "summarize: " + text,
                return_tensors="pt",
                max_length=1024,
                truncation=True
            ).to(self.device)
            
            # Determine output length based on num_sentences
            min_length = kwargs.get('min_length', max(10, num_sentences * 5))
            max_length = kwargs.get('max_length', min(142, num_sentences * 20))
            
            # Generate summary
            summary_ids = self.model.generate(
                inputs,
                max_length=max_length,
                min_length=min_length,
                length_penalty=kwargs.get('length_penalty', 2.0),
                num_beams=kwargs.get('num_beams', 4),
                early_stopping=True,
                do_sample=False
            )
            
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Calculate metrics
            self.processing_time = time.time() - start_time
            compression_ratio = self._calculate_compression_ratio(text, summary)
            
            self.last_result = {
                'summary': summary,
                'model_name': self.model_name,
                'compression_ratio': compression_ratio,
                'reading_time_original': self._calculate_reading_time(text),
                'reading_time_summary': self._calculate_reading_time(summary),
                'device': str(self.device),
                'min_length': min_length,
                'max_length': max_length
            }
            
            return {
                'summary': summary,
                'algorithm': self.name,
                'type': 'abstractive',
                'model_name': self.model_name,
                'num_sentences': len(self._split_into_sentences(summary)),
                'metadata': self.last_result
            }
            
        except Exception as e:
            raise SummarizationError(f"BART summarization failed: {str(e)}")


class T5Summarizer(BaseSummarizer):
    """
    T5 (Text-to-Text Transfer Transformer) summarizer.
    """
    
    def __init__(self, model_name: str = "t5-base"):
        super().__init__("T5")
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    def is_available(self) -> bool:
        return TRANSFORMERS_AVAILABLE
    
    def get_requirements(self) -> List[str]:
        return ["transformers", "torch"]
    
    def _load_model(self) -> None:
        """Load the T5 model and tokenizer."""
        if self.model is not None:
            return
        
        try:
            self.logger.info(f"Loading T5 model: {self.model_name}")
            self.tokenizer = T5Tokenizer.from_pretrained(
                self.model_name,
                cache_dir=settings.transformers_cache_dir
            )
            self.model = T5ForConditionalGeneration.from_pretrained(
                self.model_name,
                cache_dir=settings.transformers_cache_dir
            ).to(self.device)
            self.logger.info("T5 model loaded successfully")
        except Exception as e:
            raise ModelLoadError(f"Failed to load T5 model: {str(e)}")
    
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize text using T5 model.
        """
        self._validate_input(text, num_sentences)
        
        if not self.is_available():
            raise ModelLoadError("Transformers library is not available")
        
        start_time = time.time()
        self._load_model()
        
        try:
            # Prepare inputs with T5 task prefix
            task_prefix = "summarize: "
            if not text.startswith(task_prefix):
                text = task_prefix + text
            
            inputs = self.tokenizer.encode(
                text,
                return_tensors="pt",
                max_length=512,
                truncation=True
            ).to(self.device)
            
            # Determine output length
            max_length = kwargs.get('max_length', min(150, num_sentences * 15))
            min_length = kwargs.get('min_length', max(5, num_sentences * 3))
            
            # Generate summary
            summary_ids = self.model.generate(
                inputs,
                max_length=max_length,
                min_length=min_length,
                length_penalty=kwargs.get('length_penalty', 1.0),
                num_beams=kwargs.get('num_beams', 4),
                early_stopping=True,
                do_sample=False
            )
            
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Calculate metrics
            self.processing_time = time.time() - start_time
            compression_ratio = self._calculate_compression_ratio(text, summary)
            
            self.last_result = {
                'summary': summary,
                'model_name': self.model_name,
                'compression_ratio': compression_ratio,
                'reading_time_original': self._calculate_reading_time(text),
                'reading_time_summary': self._calculate_reading_time(summary),
                'device': str(self.device),
                'min_length': min_length,
                'max_length': max_length
            }
            
            return {
                'summary': summary,
                'algorithm': self.name,
                'type': 'abstractive',
                'model_name': self.model_name,
                'num_sentences': len(self._split_into_sentences(summary)),
                'metadata': self.last_result
            }
            
        except Exception as e:
            raise SummarizationError(f"T5 summarization failed: {str(e)}")


class OpenAISummarizer(BaseSummarizer):
    """
    OpenAI GPT-based summarizer.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        super().__init__("OpenAI")
        self.model_name = model_name
        self.client = None
    
    def is_available(self) -> bool:
        return OPENAI_AVAILABLE and settings.openai_api_key is not None
    
    def get_requirements(self) -> List[str]:
        return ["openai", "openai-api-key"]
    
    def _setup_client(self) -> None:
        """Setup OpenAI client."""
        if self.client is not None:
            return
        
        if not settings.openai_api_key:
            raise ModelLoadError("OpenAI API key is not configured")
        
        try:
            self.client = openai.OpenAI(api_key=settings.openai_api_key)
        except Exception as e:
            raise ModelLoadError(f"Failed to setup OpenAI client: {str(e)}")
    
    def summarize(self, text: str, num_sentences: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Summarize text using OpenAI API.
        """
        self._validate_input(text, num_sentences)
        
        if not self.is_available():
            raise ModelLoadError("OpenAI library is not available or API key is missing")
        
        start_time = time.time()
        self._setup_client()
        
        try:
            # Create prompt
            prompt = self._create_prompt(text, num_sentences, **kwargs)
            
            # Make API call
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates concise, accurate summaries of educational content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=kwargs.get('max_tokens', 500),
                temperature=kwargs.get('temperature', 0.3),
                top_p=kwargs.get('top_p', 0.1)
            )
            
            summary = response.choices[0].message.content.strip()
            
            # Calculate metrics
            self.processing_time = time.time() - start_time
            compression_ratio = self._calculate_compression_ratio(text, summary)
            
            self.last_result = {
                'summary': summary,
                'model_name': self.model_name,
                'compression_ratio': compression_ratio,
                'reading_time_original': self._calculate_reading_time(text),
                'reading_time_summary': self._calculate_reading_time(summary),
                'api_usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                }
            }
            
            return {
                'summary': summary,
                'algorithm': self.name,
                'type': 'abstractive',
                'model_name': self.model_name,
                'num_sentences': len(self._split_into_sentences(summary)),
                'metadata': self.last_result
            }
            
        except Exception as e:
            raise SummarizationError(f"OpenAI summarization failed: {str(e)}")
    
    def _create_prompt(self, text: str, num_sentences: int, **kwargs) -> str:
        """Create an effective prompt for summarization."""
        style = kwargs.get('style', 'academic')
        focus = kwargs.get('focus', 'comprehensive')
        
        base_prompt = f"""Please summarize the following educational text in approximately {num_sentences} sentences.
        
Focus on: {focus}
Style: {style}

Text:
{text}

Summary:"""
        
        return base_prompt