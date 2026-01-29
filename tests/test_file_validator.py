"""
Tests for the FileValidator class.
"""

import pytest
import tempfile
import os
from pathlib import Path
from lecture_notes_generator.core.validators import FileValidator
from lecture_notes_generator.core.exceptions import (
    ValidationError, UnsupportedFileTypeError, FileSizeError
)


class TestFileValidator:
    """Test cases for FileValidator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = FileValidator()
    
    def test_validate_valid_text_file(self, temp_text_file):
        """Test validation of a valid text file."""
        validated_path = self.validator.validate_file_path(temp_text_file)
        
        assert isinstance(validated_path, Path)
        assert validated_path.exists()
        assert validated_path.is_file()
    
    def test_validate_nonexistent_file(self):
        """Test validation of a non-existent file."""
        with pytest.raises(ValidationError, match="File does not exist"):
            self.validator.validate_file_path("/nonexistent/file.txt")
    
    def test_validate_unsupported_file_type(self, temp_upload_dir):
        """Test validation of unsupported file type."""
        # Create a temporary file with unsupported extension
        unsupported_file = temp_upload_dir / "test.xyz"
        unsupported_file.write_text("test content")
        
        with pytest.raises(UnsupportedFileTypeError):
            self.validator.validate_file_path(unsupported_file)
    
    def test_validate_directory(self):
        """Test validation of a directory path."""
        with pytest.raises(ValidationError, match="Path is not a file"):
            self.validator.validate_file_path("/tmp")
    
    def test_file_size_limit(self, temp_upload_dir):
        """Test file size validation."""
        # Create a small validator with low size limit
        small_validator = FileValidator(max_size_mb=0.001)  # 1KB
        
        # Create a file larger than the limit
        large_file = temp_upload_dir / "large.txt"
        large_file.write_text("x" * 2000)  # 2KB
        
        with pytest.raises(FileSizeError, match="exceeds maximum allowed size"):
            small_validator.validate_file_path(large_file)
    
    def test_is_file_allowed(self):
        """Test file type checking."""
        assert self.validator.is_file_allowed("test.txt") is True
        assert self.validator.is_file_allowed("test.pdf") is True
        assert self.validator.is_file_allowed("test.xyz") is False
        assert self.validator.is_file_allowed("test.TXT") is True  # Case insensitive
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        dangerous_name = "../../../etc/passwd"
        sanitized = self.validator.sanitize_filename(dangerous_name)
        
        assert ".." not in sanitized
        assert "/" not in sanitized
        
        test_name = "normal-file.txt"
        assert self.validator.sanitize_filename(test_name) == test_name
        
        empty_name = ""
        sanitized_empty = self.validator.sanitize_filename(empty_name)
        assert sanitized_empty == "unnamed_file"
    
    def test_get_file_hash(self, temp_text_file):
        """Test file hash calculation."""
        file_hash = self.validator.get_file_hash(temp_text_file)
        
        assert isinstance(file_hash, str)
        assert len(file_hash) == 64  # SHA-256 hash length
        assert all(c in "0123456789abcdef" for c in file_hash)
    
    def test_validate_file_object(self):
        """Test validation of file objects."""
        from io import BytesIO
        
        # Valid file object
        valid_content = b"test content"
        valid_file = BytesIO(valid_content)
        
        # Should not raise exception
        self.validator.validate_file_object(valid_file, "test.txt")
        
        # Invalid filename
        with pytest.raises(ValidationError):
            self.validator.validate_file_object(valid_file, "../../../etc/passwd")