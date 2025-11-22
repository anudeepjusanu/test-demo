#!/bin/bash

# Charanalu Playlist Backend Startup Script

echo "========================================="
echo "  Telugu Charanalu Playlist Backend"
echo "========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check for FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo ""
    echo "WARNING: FFmpeg not found!"
    echo "Please install FFmpeg for audio processing:"
    echo "  Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    echo ""
    echo "The app will run in mock mode without FFmpeg."
    echo ""
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p uploads audio output

# Start the server
echo ""
echo "Starting Flask server..."
echo "Backend API will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================="
echo ""

python app.py
