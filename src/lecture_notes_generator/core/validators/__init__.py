"""
File input validation utilities.
"""

import os
import hashlib
from pathlib import Path
from typing import Optional, List, Union, BinaryIO
from ...config.settings import settings
from ..exceptions import ValidationError, UnsupportedFileTypeError, FileSizeError


class FileValidator:
    """Validates file inputs for security and compliance."""
    
    def __init__(self, max_size_mb: Optional[int] = None, allowed_extensions: Optional[List[str]] = None):
        self.max_size_bytes = (max_size_mb or settings.max_file_size_mb) * 1024 * 1024
        self.allowed_extensions = allowed_extensions or settings.allowed_file_extensions
    
    def validate_file_path(self, file_path: Union[str, Path]) -> Path:
        """
        Validate a file path for security and existence.
        
        Args:
            file_path: Path to the file to validate
            
        Returns:
            Path object if validation passes
            
        Raises:
            ValidationError: If validation fails
        """
        path = Path(file_path)
        
        # Check if path exists
        if not path.exists():
            raise ValidationError(f"File does not exist: {file_path}")
        
        # Check if it's actually a file
        if not path.is_file():
            raise ValidationError(f"Path is not a file: {file_path}")
        
        # Check file extension
        self._validate_extension(path)
        
        # Check file size
        self._validate_size(path)
        
        # Check for path traversal
        self._validate_path_safety(path)
        
        return path
    
    def validate_file_object(self, file_obj: BinaryIO, filename: str) -> None:
        """
        Validate a file object from upload.
        
        Args:
            file_obj: File-like object to validate
            filename: Original filename
            
        Raises:
            ValidationError: If validation fails
        """
        # Validate filename
        self._validate_filename(filename)
        
        # Validate extension
        file_path = Path(filename)
        self._validate_extension(file_path)
        
        # Get file size by seeking
        current_pos = file_obj.tell()
        file_obj.seek(0, 2)  # Seek to end
        file_size = file_obj.tell()
        file_obj.seek(current_pos)  # Reset position
        
        self._validate_size_bytes(file_size, filename)
    
    def _validate_extension(self, file_path: Path) -> None:
        """Validate file extension."""
        extension = file_path.suffix.lower()
        if extension not in self.allowed_extensions:
            raise UnsupportedFileTypeError(
                f"File type '{extension}' not allowed. "
                f"Allowed types: {', '.join(self.allowed_extensions)}"
            )
    
    def _validate_size(self, file_path: Path) -> None:
        """Validate file size."""
        try:
            file_size = file_path.stat().st_size
            self._validate_size_bytes(file_size, str(file_path))
        except OSError as e:
            raise ValidationError(f"Cannot determine file size: {e}")
    
    def _validate_size_bytes(self, size_bytes: int, file_identifier: str) -> None:
        """Validate file size in bytes."""
        if size_bytes > self.max_size_bytes:
            raise FileSizeError(
                f"File size ({size_bytes / (1024*1024):.1f} MB) exceeds "
                f"maximum allowed size ({self.max_size_bytes / (1024*1024):.1f} MB): {file_identifier}"
            )
    
    def _validate_filename(self, filename: str) -> None:
        """Validate filename for security."""
        # Check for empty filename
        if not filename or filename.strip() == "":
            raise ValidationError("Filename cannot be empty")
        
        # Check for dangerous characters
        dangerous_chars = ['..', '/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in dangerous_chars:
            if char in filename:
                raise ValidationError(f"Filename contains dangerous character '{char}': {filename}")
        
        # Check filename length
        if len(filename) > 255:
            raise ValidationError(f"Filename too long (max 255 characters): {filename}")
    
    def _validate_path_safety(self, file_path: Path) -> None:
        """Validate path for security (prevent path traversal)."""
        try:
            # Resolve the absolute path
            resolved_path = file_path.resolve()
            
            # Check if path contains dangerous patterns
            path_str = str(resolved_path)
            if '..' in path_str:
                raise ValidationError(f"Path contains potentially dangerous traversal sequences: {file_path}")
            
            # On Windows, check for UNC paths and other dangerous patterns
            if os.name == 'nt':
                if path_str.startswith('\\\\'):
                    raise ValidationError(f"UNC paths not allowed: {file_path}")
                
        except (OSError, RuntimeError) as e:
            raise ValidationError(f"Invalid file path: {e}")
    
    def get_file_hash(self, file_path: Union[str, Path]) -> str:
        """
        Calculate SHA-256 hash of a file for integrity checking.
        
        Args:
            file_path: Path to the file
            
        Returns:
            SHA-256 hash as hex string
        """
        path = self.validate_file_path(file_path)
        
        sha256_hash = hashlib.sha256()
        try:
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except IOError as e:
            raise ValidationError(f"Cannot read file for hashing: {e}")
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize a filename for safe storage.
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove dangerous characters
        filename = filename.replace('..', '').replace('/', '_').replace('\\', '_')
        filename = filename.replace(':', '_').replace('*', '_').replace('?', '_')
        filename = filename.replace('"', '').replace('<', '_').replace('>', '_').replace('|', '_')
        
        # Remove leading/trailing whitespace and dots
        filename = filename.strip(' .')
        
        # Ensure filename is not empty
        if not filename:
            filename = "unnamed_file"
        
        # Ensure filename has an extension if original had one
        original_path = Path(filename)
        if original_path.suffix == "":
            # Try to add a default extension based on content type or leave as is
            pass
        
        return filename