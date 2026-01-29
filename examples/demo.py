"""
Example usage of the upgraded Lecture Notes Generator.

This example demonstrates the key features of the modernized system.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from lecture_notes_generator import FileProcessor, SummarizerFactory, FileValidator
from lecture_notes_generator.core.exceptions import LectureNotesError


def main():
    """Demonstrate the upgraded lecture notes generator."""
    print("🚀 Upgraded Lecture Notes Generator Demo")
    print("=" * 50)
    
    # Sample text about machine learning
    sample_text = """
    Machine learning is a method of data analysis that automates analytical model building. 
    It is a branch of artificial intelligence based on the idea that systems can learn from data, 
    identify patterns and make decisions with minimal human intervention. Machine learning algorithms 
    build a mathematical model based on sample data, known as training data, in order to make predictions 
    or decisions without being explicitly programmed to perform the task. The process of learning begins 
    with observations or data, such as examples, direct experience, or instruction, in order to look 
    for patterns in data and make better decisions in the future based on the examples that we provide. 
    The primary aim is to allow the computers to learn automatically without human intervention or assistance 
    and adjust actions accordingly. Some of the most common machine learning algorithms include supervised 
    learning, unsupervised learning, and reinforcement learning. These algorithms are used in various 
    applications such as image recognition, speech recognition, natural language processing, and 
    recommendation systems.
    """.strip()
    
    try:
        # 1. Text Processing Demo
        print("\n1️⃣ Text Processing Demo")
        print("-" * 30)
        
        processor = FileProcessor()
        text_processor = processor.text_processor
        
        # Clean and analyze text
        cleaned_text = text_processor.clean_text(sample_text)
        statistics = text_processor.get_text_statistics(cleaned_text)
        key_terms = text_processor.extract_key_terms(cleaned_text, max_terms=10)
        quality = text_processor.validate_text_quality(cleaned_text)
        
        print(f"📊 Text Statistics:")
        print(f"   - Words: {statistics['word_count']}")
        print(f"   - Sentences: {statistics['sentence_count']}")
        print(f"   - Reading time: {statistics['reading_time_minutes']} minutes")
        print(f"   - Quality confidence: {quality['confidence']:.2f}")
        
        print(f"\n🔑 Key Terms:")
        for i, term_info in enumerate(key_terms[:5], 1):
            print(f"   {i}. {term_info['term']} ({term_info['frequency']} times)")
        
        # 2. Summarization Demo
        print(f"\n2️⃣ Smart Summarization Demo")
        print("-" * 30)
        
        factory = SummarizerFactory()
        
        # Get available summarizers
        available = factory.get_available_summarizers()
        print("🧠 Available Summarizers:")
        for name, info in available.items():
            status = "✅" if info['available'] else "❌"
            print(f"   {status} {name.upper()}: {info['description']}")
        
        # Smart summarization
        print(f"\n🔄 Generating Smart Summary (3 sentences)...")
        try:
            summary_result = factory.create_smart_summarizer(
                cleaned_text, 
                num_sentences=3,
                quality_requirement='balanced'
            )
            
            summary = summary_result['summary']
            metadata = summary_result['metadata']
            
            print(f"\n📝 Summary:")
            print(f"   {summary}")
            
            print(f"\n📊 Summary Metadata:")
            print(f"   - Algorithm: {summary_result.get('algorithm', 'unknown')}")
            print(f"   - Type: {summary_result.get('type', 'unknown')}")
            print(f"   - Recommended: {metadata.get('recommended_algorithm', 'unknown')}")
            print(f"   - Reason: {metadata.get('recommendation_reason', 'unknown')}")
            print(f"   - Processing time: {metadata.get('processing_time_seconds', 0):.3f}s")
            
        except Exception as e:
            print(f"❌ Smart summarization failed: {e}")
            print("💡 This is expected if AI models are not installed")
        
        # 3. Basic Extractive Summarization (always available)
        print(f"\n🔄 Trying Basic LSA Summarization...")
        try:
            lsa_summarizer = factory.get_summarizer('lsa')
            lsa_result = lsa_summarizer.summarize(cleaned_text, num_sentences=3)
            
            print(f"\n📝 LSA Summary:")
            print(f"   {lsa_result['summary']}")
            print(f"   - Processing time: {lsa_result['metadata']['processing_time_seconds']:.3f}s")
            
        except Exception as e:
            print(f"❌ LSA summarization failed: {e}")
        
        # 4. Security Demo
        print(f"\n4️⃣ Security Validation Demo")
        print("-" * 30)
        
        validator = FileValidator()
        
        # Test file type validation
        print("🔒 File Type Validation:")
        print(f"   ✅ test.txt: {validator.is_file_allowed('test.txt')}")
        print(f"   ✅ test.pdf: {validator.is_file_allowed('test.pdf')}")
        print(f"   ❌ test.exe: {validator.is_file_allowed('test.exe')}")
        
        # Test filename sanitization
        print(f"\n🧹 Filename Sanitization:")
        dangerous_files = [
            "../../../etc/passwd",
            "normal-file.txt",
            "file with spaces.pdf",
            ""
        ]
        
        for filename in dangerous_files:
            sanitized = validator.sanitize_filename(filename)
            print(f"   '{filename}' → '{sanitized}'")
        
        print(f"\n✅ Demo completed successfully!")
        print("💡 Install all dependencies with: pip install -r requirements.txt")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()