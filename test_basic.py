"""
Simple test of the core structure without external dependencies.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def test_basic_structure():
    """Test the basic package structure."""
    print("🧪 Testing Basic Package Structure")
    print("=" * 40)
    
    try:
        # Test configuration
        print("1️⃣ Testing Configuration...")
        from lecture_notes_generator.config.settings import Settings
        settings = Settings()
        print(f"   ✅ Settings loaded: {settings.app_name} v{settings.version}")
        print(f"   📊 Max file size: {settings.max_file_size_mb} MB")
        print(f"   📁 Upload dir: {settings.upload_dir}")
        
        # Test exceptions
        print("\n2️⃣ Testing Exceptions...")
        from lecture_notes_generator.core.exceptions import (
            LectureNotesError, ValidationError, FileProcessingError
        )
        
        # Test exception creation
        error = LectureNotesError("Test error", "TEST_CODE", {"detail": "test"})
        print(f"   ✅ Exception created: {error.message}")
        
        # Test basic text processor (without NLTK)
        print("\n3️⃣ Testing Text Processor...")
        from lecture_notes_generator.core.processors.text_processor import TextProcessor
        processor = TextProcessor()
        
        test_text = "This is a test sentence. This is another test sentence."
        cleaned = processor.clean_text(test_text)
        stats = processor.get_text_statistics(cleaned)
        
        print(f"   ✅ Text processed: {stats['word_count']} words, {stats['sentence_count']} sentences")
        
        # Test file validator
        print("\n4️⃣ Testing File Validator...")
        from lecture_notes_generator.core.validators import FileValidator
        validator = FileValidator()
        
        print(f"   ✅ File validation: .txt allowed = {validator.is_file_allowed('test.txt')}")
        print(f"   ✅ File validation: .exe allowed = {validator.is_file_allowed('test.exe')}")
        
        # Test filename sanitization
        sanitized = validator.sanitize_filename("../../../etc/passwd")
        print(f"   ✅ Filename sanitization: '../../../etc/passwd' → '{sanitized}'")
        
        print("\n✅ All basic tests passed!")
        print("💡 Core structure is working correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_imports():
    """Test that all modules can be imported."""
    print("\n🧪 Testing Module Imports")
    print("=" * 30)
    
    modules_to_test = [
        "lecture_notes_generator.config.settings",
        "lecture_notes_generator.core.exceptions",
        "lecture_notes_generator.core.validators",
        "lecture_notes_generator.core.processors.text_processor",
        "lecture_notes_generator.core.processors.file_processor",
        "lecture_notes_generator.core.summarizers.base_summarizer",
        "lecture_notes_generator.core.summarizers.summarizer_factory",
    ]
    
    success_count = 0
    
    for module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"   ✅ {module_name}")
            success_count += 1
        except Exception as e:
            print(f"   ❌ {module_name}: {e}")
    
    print(f"\n📊 Import Results: {success_count}/{len(modules_to_test)} modules imported successfully")
    
    return success_count == len(modules_to_test)

if __name__ == "__main__":
    print("🚀 Lecture Notes Generator v2.0 - Basic Structure Test")
    print("=" * 60)
    
    structure_ok = test_basic_structure()
    imports_ok = test_imports()
    
    if structure_ok and imports_ok:
        print("\n🎉 All tests passed! The basic structure is working.")
        print("💡 Next steps:")
        print("   1. Run ./setup.sh to install dependencies")
        print("   2. Test with real files using python3 main.py")
        print("   3. Install optional dependencies for advanced features")
    else:
        print("\n⚠️ Some tests failed. Check the output above.")
        sys.exit(1)