#!/bin/bash
# Script untuk menjalankan aplikasi CS Evaluation

echo "🚀 Starting CS Performance Evaluation App..."

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if requirements are installed
python -c "import streamlit" 2>/dev/null || {
    echo "📦 Installing requirements..."
    pip install -r requirements.txt
}

# Run the application
echo "🌟 Launching application..."
echo "📱 Access the app at: http://localhost:8501"
python -m streamlit run app.py --server.port 8501

echo "👋 Application stopped."
