@echo off
REM Script untuk menjalankan aplikasi CS Evaluation di Windows

echo 🚀 Starting CS Performance Evaluation App...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing requirements...
    pip install -r requirements.txt
)

REM Run the application
echo 🌟 Launching application...
echo 📱 Access the app at: http://localhost:8501
python -m streamlit run app.py --server.port 8501

echo 👋 Application stopped.
pause
