# 🚀 AI-Powered Automated Lecture Notes Generator v2.0

A modern, secure, and scalable solution for converting lecture materials into intelligent, structured notes using advanced AI techniques.

## ✨ Key Features

### 🧠 Advanced AI Summarization
- **Extractive Summarization**: LSA, TextRank algorithms
- **Abstractive Summarization**: BART, T5, OpenAI GPT models
- **Smart Algorithm Selection**: Automatically chooses the best method
- **Quality Metrics**: ROUGE scores and readability analysis

### 📄 Multi-Format Support
- **Text Files**: `.txt`
- **PDF Documents**: `.pdf` with full text extraction
- **Presentations**: `.pptx` with slide text extraction
- **Word Documents**: `.docx` support
- **Images**: `.jpg`, `.jpeg`, `.png` with OCR

### 🔒 Security & Validation
- **Input Validation**: Comprehensive file validation and sanitization
- **Path Security**: Protection against path traversal attacks
- **File Size Limits**: Configurable size restrictions
- **Error Handling**: Graceful error handling with detailed feedback

### 🎯 Intelligent Processing
- **Text Quality Assessment**: Automatic quality scoring
- **Key Term Extraction**: Identify important concepts
- **Reading Time Estimation**: Calculate study time
- **Content Statistics**: Detailed text analytics

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Tesseract OCR (for image processing)

### Quick Install
```bash
# Clone the repository
git clone https://github.com/yourusername/lecture-notes-generator.git
cd lecture-notes-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR
# macOS: brew install tesseract
# Ubuntu: sudo apt install tesseract-ocr
# Windows: Download from https://github.com/tesseract-ocr/tesseract/wiki
```

### Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# Set OPENAI_API_KEY if using OpenAI models
# Adjust file size limits and other preferences
```

## 🚀 Quick Start

### Command Line Interface
```bash
# Interactive mode
python main.py

# Direct file processing
python main.py --file lecture.txt --summarizer bart --sentences 5

# Compare summarizers
python main.py --compare lecture.pdf --sentences 3
```

### Python API
```python
from lecture_notes_generator import FileProcessor, SummarizerFactory

# Process a file
processor = FileProcessor()
result = processor.extract_text_from_file("lecture.pdf")

# Generate summary
factory = SummarizerFactory()
summary_result = factory.create_smart_summarizer(result['text'], num_sentences=5)

print(f"Summary: {summary_result['summary']}")
print(f"Algorithm: {summary_result['algorithm']}")
```

## 📊 Available Summarizers

| Algorithm | Type | Description | Speed | Quality |
|-----------|------|-------------|-------|---------|
| **LSA** | Extractive | Latent Semantic Analysis | ⚡ Fast | 📊 Good |
| **TextRank** | Extractive | Graph-based ranking | ⚡ Fast | 📊 Good |
| **BART** | Abstractive | Transformer model | 🐢 Medium | 🌟 Excellent |
| **T5** | Abstractive | Text-to-Text Transformer | 🐢 Medium | 🌟 Excellent |
| **OpenAI** | Abstractive | GPT-based summarization | 🐌 Slow | 🏆 Best |

## 🎯 Use Cases

### For Students
- **Lecture Notes**: Convert class recordings and slides into study notes
- **Research Summaries**: Quickly understand academic papers
- **Exam Preparation**: Create concise summaries of course materials

### For Educators
- **Content Creation**: Generate study guides from course materials
- **Accessibility**: Create text versions of multimedia content
- **Curriculum Development**: Summarize educational resources

### For Researchers
- **Literature Review**: Quickly analyze research papers
- **Conference Notes**: Summarize presentations and talks
- **Knowledge Management**: Organize and condense information

## 🔧 Configuration

### Environment Variables
```bash
# File Processing
MAX_FILE_SIZE_MB=50
ALLOWED_FILE_EXTENSIONS=.txt,.pdf,.pptx,.docx,.jpg,.jpeg,.png
UPLOAD_DIR=uploads
TEMP_DIR=temp

# OCR Configuration
TESSERACT_CMD=/usr/bin/tesseract  # Set your Tesseract path
TESSERACT_TIMEOUT=30

# Summarization
DEFAULT_SUMMARY_SENTENCES=5
MAX_SUMMARY_SENTENCES=20

# AI Models
TRANSFORMERS_CACHE_DIR=./models
OPENAI_API_KEY=your_api_key_here

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### Advanced Configuration
```python
from lecture_notes_generator.config import settings

# Update settings programmatically
settings.max_file_size_mb = 100
settings.default_summary_sentences = 7
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test
pytest tests/test_text_processor.py -v
```

## 📁 Project Structure

```
lecture-notes-generator/
├── src/
│   └── lecture_notes_generator/
│       ├── core/
│       │   ├── processors/          # Text and file processing
│       │   ├── summarizers/        # AI summarization algorithms
│       │   ├── validators/         # Input validation
│       │   └── exceptions.py       # Custom exceptions
│       ├── config/                 # Configuration management
│       ├── utils/                  # Utility functions
│       └── ui/                     # User interfaces
├── tests/                          # Test suite
├── docs/                           # Documentation
├── examples/                       # Usage examples
├── main.py                         # CLI application
├── requirements.txt                # Dependencies
└── pyproject.toml                 # Project configuration
```

## 🔍 Examples

### Basic Usage
```python
# Simple file processing
from lecture_notes_generator import FileProcessor

processor = FileProcessor()
result = processor.extract_text_from_file("notes.txt")

print(f"Words: {result['statistics']['word_count']}")
print(f"Key terms: {[t['term'] for t in result['key_terms'][:5]]}")
```

### Advanced Summarization
```python
# Compare different summarizers
from lecture_notes_generator import SummarizerFactory

factory = SummarizerFactory()
comparison = factory.compare_summarizers(text, algorithms=['lsa', 'bart', 't5'])

for algorithm, result in comparison['results'].items():
    if 'error' not in result:
        print(f"{algorithm}: {result['summary'][:100]}...")
```

### Custom Configuration
```python
# Custom validator with different limits
from lecture_notes_generator.core.validators import FileValidator

validator = FileValidator(max_size_mb=100, allowed_extensions=['.pdf', '.docx'])
processor = FileProcessor(validator)
```

## 🐛 Troubleshooting

### Common Issues

**Tesseract not found**
```bash
# Check if Tesseract is installed
tesseract --version

# Set the path in .env
TESSERACT_CMD=/usr/local/bin/tesseract
```

**Memory issues with large models**
```python
# Use smaller models or cleanup
factory = SummarizerFactory()
factory.cleanup_models()  # Free memory
```

**File processing errors**
```python
# Check file quality
quality = processor.text_processor.validate_text_quality(text)
if not quality['is_valid']:
    print("Issues:", quality['issues'])
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Sumy** - Extractive summarization algorithms
- **Hugging Face Transformers** - Abstractive summarization models
- **NLTK** - Natural language processing tools
- **OpenAI** - GPT API access

## 📞 Support

- 📧 Email: support@lecturenotes.ai
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/lecture-notes-generator/issues)
- 📖 Documentation: [Read the Docs](https://lecture-notes-generator.readthedocs.io/)

---

Made with ❤️ and 🤖 for better learning!