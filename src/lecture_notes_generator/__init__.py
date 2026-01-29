"""
AI-Powered Automated Lecture Notes Generator

A modern, secure, and scalable solution for converting lecture materials
into intelligent, structured notes using advanced AI techniques.
"""

__version__ = "2.0.0"
__author__ = "Jayesh RL"
__email__ = "contact@lecturenotes.ai"

from .core.processors import FileProcessor, TextProcessor
from .core.summarizers import SummarizerFactory
from .core.validators import FileValidator
from .config.settings import Settings

__all__ = [
    "FileProcessor",
    "TextProcessor", 
    "SummarizerFactory",
    "FileValidator",
    "Settings"
]