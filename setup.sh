#!/bin/bash

# Setup script for Lecture Notes Generator v2.0
echo "🚀 Setting up AI-Powered Lecture Notes Generator v2.0"
echo "=================================================="

# Check Python version
python_version=$(python3 --version 2>&1)
echo "📋 Python version: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install basic dependencies
echo "📥 Installing basic dependencies..."
pip install pydantic python-dotenv

# Try to install additional dependencies
echo "📥 Installing text processing dependencies..."
pip install nltk sumy || echo "⚠️ Some NLP dependencies failed to install"

echo "📥 Installing document processing..."
pip install PyPDF2 python-pptx python-docx || echo "⚠️ Some document processors failed to install"

echo "📥 Installing image processing..."
pip install Pillow pytesseract || echo "⚠️ OCR dependencies failed to install"

echo "📥 Installing machine learning..."
pip install scikit-learn || echo "⚠️ ML dependencies failed to install"

echo "📥 Installing advanced AI (optional)..."
pip install transformers torch || echo "⚠️ Advanced AI models failed to install"
pip install openai || echo "⚠️ OpenAI integration failed to install"

echo "📥 Installing development tools..."
pip install pytest black isort || echo "⚠️ Development tools failed to install"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads temp logs

# Download NLTK data
echo "📥 Downloading NLTK data..."
python3 -c "
import nltk
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    print('✅ NLTK data downloaded successfully')
except Exception as e:
    print(f'⚠️ NLTK data download failed: {e}')
"

# Run demo
echo ""
echo "🎯 Running demo..."
python3 examples/demo.py

echo ""
echo "✅ Setup complete!"
echo "💡 To activate the environment in the future, run:"
echo "   source venv/bin/activate"
echo ""
echo "🚀 To run the application:"
echo "   python3 main.py"
echo ""
echo "📖 For more information, see README.md"