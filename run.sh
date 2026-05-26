#!/bin/bash

# LoadMind Analytics - Linux/Mac Startup Script

echo "============================================"
echo "LoadMind Analytics - Flask Backend"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Check if requirements are installed
if ! pip show Flask &> /dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
else
    echo "✓ Dependencies already installed"
fi

# Run the Flask app
echo ""
echo "============================================"
echo "Starting LoadMind Analytics..."
echo "============================================"
echo ""
echo "Backend: http://localhost:5000"
echo "Frontend: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""

python3 flask_app.py
