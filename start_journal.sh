#!/bin/bash
# Bayesian Brain Journal Web GUI Launcher

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

echo "🧠 Launching Bayesian Brain Journal Web GUI..."

# Check if Python 3 is available
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Python not found. Please install Python 3."
    exit 1
fi

# Change to the script directory and run the web GUI
cd "$SCRIPT_DIR"

# Launch the web-based GUI (no external dependencies required)
echo "✅ Starting web-based journal interface..."
echo "🌐 This will open in your default web browser"
$PYTHON_CMD data/simple_web_journal.py

echo "👋 Web GUI closed. Happy journaling!"
