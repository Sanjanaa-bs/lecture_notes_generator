"""
File processor for handling different document types with improved error handling.
"""

import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, Union
from io import BytesIO
import logging

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

try:
    from PIL import Image
    import pytesseract
except ImportError:
    Image = None
    pytesseract = None

try:
    from docx import Document
except ImportError:
    Document = None

from ...config.settings import settings
from ..exceptions import (
    FileProcessingError, OCRError, TextExtractionError, 
    UnsupportedFileTypeError, ModelLoadError
)
from ..validators import FileValidator
from .text_processor import TextProcessor


class FileProcessor:
    """
    Processes various file types and extracts text content.
    Supports PDF, PPTX, DOCX, TXT, and image files.
    """
    
    def __init__(self, validator: Optional[FileValidator] = None):
        self.validator = validator or FileValidator()
        self.text_processor = TextProcessor()
        self.logger = logging.getLogger(__name__)
        
        # Configure OCR if available
        if pytesseract and settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
    
    def extract_text_from_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Extract text from a file based on its type.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        file_path = self.validator.validate_file_path(file_path)
        
        try:
            # Determine file type and extract text
            file_extension = file_path.suffix.lower()
            
            if file_extension == '.txt':
                text = self._extract_from_text_file(file_path)
                method = 'text_file'
            elif file_extension == '.pdf':
                text = self._extract_from_pdf(file_path)
                method = 'pdf'
            elif file_extension == '.pptx':
                text = self._extract_from_pptx(file_path)
                method = 'pptx'
            elif file_extension == '.docx':
                text = self._extract_from_docx(file_path)
                method = 'docx'
            elif file_extension in ['.jpg', '.jpeg', '.png']:
                text = self._extract_from_image(file_path)
                method = 'ocr'
            else:
                raise UnsupportedFileTypeError(f"Unsupported file type: {file_extension}")
            
            # Clean and validate the extracted text
            cleaned_text = self.text_processor.clean_text(text)
            text_quality = self.text_processor.validate_text_quality(cleaned_text)
            
            # Get file metadata
            file_stats = file_path.stat()
            
            return {
                'text': cleaned_text,
                'raw_text': text,
                'file_path': str(file_path),
                'file_extension': file_extension,
                'extraction_method': method,
                'file_size_bytes': file_stats.st_size,
                'text_quality': text_quality,
                'statistics': self.text_processor.get_text_statistics(cleaned_text),
                'key_terms': self.text_processor.extract_key_terms(cleaned_text)
            }
            
        except Exception as e:
            if isinstance(e, (FileProcessingError, UnsupportedFileTypeError)):
                raise
            else:
                raise FileProcessingError(f"Failed to process file {file_path}: {str(e)}")
    
    def extract_text_from_uploaded_file(self, file_obj: BytesIO, filename: str) -> Dict[str, Any]:
        """
        Extract text from an uploaded file object.
        
        Args:
            file_obj: File-like object from upload
            filename: Original filename
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        # Validate the uploaded file
        self.validator.validate_file_object(file_obj, filename)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
            temp_file.write(file_obj.read())
            temp_path = temp_file.name
        
        try:
            # Extract text using the temporary file
            result = self.extract_text_from_file(temp_path)
            
            # Update file path to show original filename
            result['original_filename'] = filename
            result['file_path'] = filename  # Don't expose temp path
            
            return result
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_path)
            except OSError:
                pass
    
    def _extract_from_text_file(self, file_path: Path) -> str:
        """Extract text from a plain text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue
            raise TextExtractionError(f"Cannot decode text file: {file_path}")
        except IOError as e:
            raise TextExtractionError(f"Cannot read text file: {e}")
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from a PDF file."""
        if not PyPDF2:
            raise FileProcessingError("PyPDF2 is not installed")
        
        try:
            text = ""
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                
                for page_num, page in enumerate(reader.pages):
                    try:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
                    except Exception as e:
                        self.logger.warning(f"Failed to extract text from page {page_num}: {e}")
                        continue
                
            return text
            
        except Exception as e:
            raise TextExtractionError(f"Failed to extract text from PDF: {e}")
    
    def _extract_from_pptx(self, file_path: Path) -> str:
        """Extract text from a PowerPoint file."""
        if not Presentation:
            raise FileProcessingError("python-pptx is not installed")
        
        try:
            text = ""
            prs = Presentation(file_path)
            
            for slide_num, slide in enumerate(prs.slides):
                slide_text = f"\n--- Slide {slide_num + 1} ---\n"
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text += shape.text + "\n"
                
                # Extract text from tables
                if hasattr(shape, 'table'):
                    table_text = self._extract_from_table(shape.table)
                    slide_text += table_text + "\n"
                
                text += slide_text
            
            return text
            
        except Exception as e:
            raise TextExtractionError(f"Failed to extract text from PowerPoint: {e}")
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from a Word document."""
        if not Document:
            raise FileProcessingError("python-docx is not installed")
        
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                table_text = self._extract_from_docx_table(table)
                text += table_text + "\n"
            
            return text
            
        except Exception as e:
            raise TextExtractionError(f"Failed to extract text from Word document: {e}")
    
    def _extract_from_image(self, file_path: Path) -> str:
        """Extract text from an image using OCR."""
        if not Image or not pytesseract:
            raise FileProcessingError("Pillow and pytesseract are required for image processing")
        
        try:
            # Open and preprocess image
            image = Image.open(file_path)
            
            # Convert to grayscale for better OCR
            if image.mode != 'L':
                image = image.convert('L')
            
            # Perform OCR with timeout
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError("OCR processing timed out")
            
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(settings.tesseract_timeout)
            
            try:
                text = pytesseract.image_to_string(image)
                signal.alarm(0)  # Cancel alarm
                return text
            except TimeoutError:
                signal.alarm(0)
                raise OCRError(f"OCR processing timed out after {settings.tesseract_timeout} seconds")
            
        except OCRError:
            raise
        except Exception as e:
            raise OCRError(f"Failed to extract text from image: {e}")
    
    def _extract_from_table(self, table) -> str:
        """Extract text from a PowerPoint table."""
        table_text = "\n--- Table ---\n"
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                if cell.text.strip():
                    row_text.append(cell.text.strip())
            if row_text:
                table_text += " | ".join(row_text) + "\n"
        return table_text + "--- End Table ---\n"
    
    def _extract_from_docx_table(self, table) -> str:
        """Extract text from a Word document table."""
        table_text = "\n--- Table ---\n"
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text.strip():
                        row_text.append(paragraph.text.strip())
            if row_text:
                table_text += " | ".join(row_text) + "\n"
        return table_text + "--- End Table ---\n"
    
    def get_supported_formats(self) -> Dict[str, list]:
        """
        Get information about supported file formats and their requirements.
        
        Returns:
            Dictionary mapping format types to supported extensions and requirements
        """
        return {
            'text_files': {
                'extensions': ['.txt'],
                'description': 'Plain text files',
                'required_libraries': []
            },
            'pdf_files': {
                'extensions': ['.pdf'],
                'description': 'PDF documents',
                'required_libraries': ['PyPDF2'],
                'installed': PyPDF2 is not None
            },
            'powerpoint': {
                'extensions': ['.pptx'],
                'description': 'PowerPoint presentations',
                'required_libraries': ['python-pptx'],
                'installed': Presentation is not None
            },
            'word_documents': {
                'extensions': ['.docx'],
                'description': 'Microsoft Word documents',
                'required_libraries': ['python-docx'],
                'installed': Document is not None
            },
            'images': {
                'extensions': ['.jpg', '.jpeg', '.png'],
                'description': 'Image files (OCR)',
                'required_libraries': ['Pillow', 'pytesseract'],
                'installed': Image is not None and pytesseract is not None
            }
        }