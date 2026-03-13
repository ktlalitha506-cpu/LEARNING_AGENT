@echo off
REM AI Learning Agent - Setup and Run Script for Windows

echo.
echo ======================================
echo AI Learning Agent - LMS Setup
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python found: 
python --version

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo.
    echo [2/5] Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
) else (
    echo.
    echo [2/5] Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo.
echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Run the application
echo.
echo [5/5] Starting AI Learning Agent...
echo.
echo ======================================
echo Server is running at http://localhost:5000
echo Press Ctrl+C to stop the server
echo ======================================
echo.

python app.py

pause
