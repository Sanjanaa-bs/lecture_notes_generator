"""
Command Line Interface for the upgraded Lecture Notes Generator.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    from lecture_notes_generator import (
        FileProcessor, 
        SummarizerFactory,
        FileValidator,
        settings
    )
    from lecture_notes_generator.core.exceptions import LectureNotesError
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please install dependencies with: pip install -r requirements.txt")
    sys.exit(1)


def display_welcome():
    """Display welcome message."""
    print("=" * 60)
    print("🚀 AI-Powered Lecture Notes Generator v2.0")
    print("=" * 60)
    print("Modern, secure, and intelligent lecture summarization")
    print()


def display_menu():
    """Display main menu."""
    print("\n📋 Main Menu:")
    print("1. Process a file")
    print("2. Compare summarizers")
    print("3. View supported formats")
    print("4. Configuration info")
    print("0. Exit")
    print()


def process_file_workflow():
    """Handle file processing workflow."""
    print("\n📁 File Processing")
    print("-" * 30)
    
    # Get file path
    file_path = input("Enter file path: ").strip()
    if not file_path:
        print("❌ No file path provided.")
        return
    
    try:
        # Initialize components
        validator = FileValidator()
        processor = FileProcessor(validator)
        
        print(f"🔄 Processing file: {file_path}")
        
        # Extract text
        result = processor.extract_text_from_file(file_path)
        
        print(f"✅ Text extracted successfully!")
        print(f"📊 Statistics:")
        print(f"   - Words: {result['statistics']['word_count']}")
        print(f"   - Sentences: {result['statistics']['sentence_count']}")
        print(f"   - Reading time: {result['statistics']['reading_time_minutes']} min")
        print(f"   - Quality confidence: {result['text_quality']['confidence']:.2f}")
        
        if result['text_quality']['issues']:
            print(f"⚠️  Quality issues: {', '.join(result['text_quality']['issues'])}")
        
        # Summarization options
        if result['statistics']['sentence_count'] > 2:
            print(f"\n🧠 Summarization Options:")
            print("1. Smart auto-selection")
            print("2. LSA (fast, extractive)")
            print("3. TextRank (graph-based)")
            print("4. BART (abstractive)")
            print("5. T5 (abstractive)")
            
            choice = input("Choose summarizer (1-5, default=1): ").strip() or "1"
            
            num_sentences = input("Number of sentences (default=5): ").strip()
            try:
                num_sentences = int(num_sentences) if num_sentences else 5
            except ValueError:
                num_sentences = 5
            
            # Initialize summarizer factory
            factory = SummarizerFactory()
            
            algorithm_map = {
                "1": "smart",
                "2": "lsa", 
                "3": "textrank",
                "4": "bart",
                "5": "t5"
            }
            
            algorithm = algorithm_map.get(choice, "smart")
            
            print(f"\n🔄 Generating summary using {algorithm}...")
            
            try:
                if algorithm == "smart":
                    summary_result = factory.create_smart_summarizer(
                        result['text'], 
                        num_sentences=num_sentences
                    )
                else:
                    summarizer = factory.get_summarizer(algorithm)
                    summary_result = summarizer.summarize(result['text'], num_sentences)
                
                summary = summary_result['summary']
                metadata = summary_result['metadata']
                
                print(f"\n📝 Summary:")
                print("-" * 40)
                print(summary)
                print("-" * 40)
                
                print(f"\n📊 Summary Stats:")
                print(f"   - Algorithm: {summary_result.get('algorithm', algorithm)}")
                print(f"   - Type: {summary_result.get('type', 'unknown')}")
                print(f"   - Sentences: {summary_result.get('num_sentences', 'unknown')}")
                print(f"   - Processing time: {metadata.get('processing_time_seconds', 0):.2f}s")
                print(f"   - Compression ratio: {metadata.get('compression_ratio', 0):.2f}")
                
            except LectureNotesError as e:
                print(f"❌ Summarization failed: {e}")
        
        # Display key terms
        if result['key_terms']:
            print(f"\n🔑 Key Terms:")
            for term_info in result['key_terms'][:10]:
                print(f"   • {term_info['term']} ({term_info['frequency']} times)")
    
    except LectureNotesError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


def compare_summarizers_workflow():
    """Handle summarizer comparison workflow."""
    print("\n🆚 Summarizer Comparison")
    print("-" * 30)
    
    file_path = input("Enter file path for comparison: ").strip()
    if not file_path:
        print("❌ No file path provided.")
        return
    
    try:
        # Extract text first
        processor = FileProcessor()
        result = processor.extract_text_from_file(file_path)
        text = result['text']
        
        num_sentences = input("Number of sentences for summaries (default=3): ").strip()
        try:
            num_sentences = int(num_sentences) if num_sentences else 3
        except ValueError:
            num_sentences = 3
        
        print(f"\n🔄 Running comparison...")
        
        # Compare summarizers
        factory = SummarizerFactory()
        comparison = factory.compare_summarizers(text, num_sentences=num_sentences)
        
        print(f"\n📊 Comparison Results:")
        print("=" * 50)
        
        for algorithm, result_data in comparison['results'].items():
            if 'error' in result_data:
                print(f"\n❌ {algorithm.upper()}: {result_data['error']}")
                continue
            
            summary = result_data['summary']
            metadata = result_data['metadata']
            
            print(f"\n🧠 {algorithm.upper()} ({result_data.get('type', 'unknown')}):")
            print("-" * 30)
            print(f"{summary[:100]}..." if len(summary) > 100 else summary)
            print(f"Processing time: {metadata.get('processing_time_seconds', 0):.2f}s")
    
    except Exception as e:
        print(f"❌ Comparison failed: {e}")


def display_supported_formats():
    """Display supported file formats."""
    print("\n📄 Supported File Formats")
    print("-" * 30)
    
    processor = FileProcessor()
    formats = processor.get_supported_formats()
    
    for format_type, info in formats.items():
        status = "✅" if info.get('installed', True) else "❌"
        print(f"{status} {format_type.replace('_', ' ').title()}")
        print(f"   Extensions: {', '.join(info['extensions'])}")
        print(f"   Description: {info['description']}")
        if info.get('required_libraries'):
            libs = info['required_libraries']
            print(f"   Required: {', '.join(libs)}")
        print()


def display_config_info():
    """Display configuration information."""
    print("\n⚙️  Configuration")
    print("-" * 30)
    
    factory = SummarizerFactory()
    available = factory.get_available_summarizers()
    
    print("🧠 Available Summarizers:")
    for name, info in available.items():
        status = "✅" if info['available'] else "❌"
        print(f"{status} {name.upper()}: {info['description']}")
        if info['requirements']:
            print(f"   Requirements: {', '.join(info['requirements'])}")
    
    print(f"\n📁 File Settings:")
    print(f"   Max file size: {settings.max_file_size_mb} MB")
    print(f"   Allowed extensions: {', '.join(settings.allowed_file_extensions)}")
    print(f"   Upload directory: {settings.upload_dir}")
    print(f"   Default summary sentences: {settings.default_summary_sentences}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="AI-Powered Lecture Notes Generator")
    parser.add_argument("--file", "-f", help="Process a file directly")
    parser.add_argument("--summarizer", "-s", help="Summarizer to use", 
                       choices=["lsa", "textrank", "bart", "t5", "smart"])
    parser.add_argument("--sentences", "-n", type=int, default=5, 
                       help="Number of sentences in summary")
    parser.add_argument("--compare", "-c", help="Compare summarizers on a file")
    
    args = parser.parse_args()
    
    display_welcome()
    
    # Handle command line arguments
    if args.file:
        try:
            processor = FileProcessor()
            result = processor.extract_text_from_file(args.file)
            text = result['text']
            
            factory = SummarizerFactory()
            algorithm = args.summarizer or "smart"
            
            if algorithm == "smart":
                summary_result = factory.create_smart_summarizer(text, args.sentences)
            else:
                summarizer = factory.get_summarizer(algorithm)
                summary_result = summarizer.summarize(text, args.sentences)
            
            print(f"📝 Summary ({algorithm}):")
            print("=" * 40)
            print(summary_result['summary'])
            
        except Exception as e:
            print(f"❌ Error: {e}")
        return
    
    if args.compare:
        try:
            processor = FileProcessor()
            result = processor.extract_text_from_file(args.compare)
            text = result['text']
            
            factory = SummarizerFactory()
            comparison = factory.compare_summarizers(text, args.sentences)
            
            for algorithm, result_data in comparison['results'].items():
                if 'error' not in result_data:
                    print(f"\n🧠 {algorithm.upper()}:")
                    print(result_data['summary'])
        except Exception as e:
            print(f"❌ Error: {e}")
        return
    
    # Interactive menu
    while True:
        display_menu()
        choice = input("Enter choice: ").strip()
        
        if choice == "0":
            print("👋 Goodbye!")
            break
        elif choice == "1":
            process_file_workflow()
        elif choice == "2":
            compare_summarizers_workflow()
        elif choice == "3":
            display_supported_formats()
        elif choice == "4":
            display_config_info()
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()