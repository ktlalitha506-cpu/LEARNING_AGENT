#!/bin/bash
# AI Learning Agent - Setup and Run Script for macOS/Linux

echo ""
echo "======================================"
echo "AI Learning Agent - LMS Setup"
echo "======================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.7+ from https://www.python.org/"
    exit 1
fi

echo "[1/5] Python found:"
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "[2/5] Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created!"
else
    echo ""
    echo "[2/5] Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "[3/5] Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo ""
echo "[4/5] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

# Run the application
echo ""
echo "[5/5] Starting AI Learning Agent..."
echo ""
echo "======================================"
echo "Server is running at http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo "======================================"
echo ""

python3 app.py
