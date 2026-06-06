#!/bin/bash
# VoiceAI Fox - Quick Start Script

echo "🦊 VoiceAI Fox - Startup Script"
echo "================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --quiet -r requirements.txt

# Check .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

# Create data directories
mkdir -p data/logs data/uploads data/snapshots

# Start backend
echo "Starting VoiceAI Fox Backend..."
echo "The API will be available at http://localhost:5000"
echo "The Frontend will be available at http://localhost:8000"
echo "Press Ctrl+C to stop"

python backend/app.py
