#!/bin/bash
# Setup script for Project B (Post-Optimization)

echo "Setting up Project B - Post-Optimization Implementation"
echo "========================================================"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements_optimized.txt

# Create necessary directories
echo "Creating directory structure..."
mkdir -p data
mkdir -p logs
mkdir -p performance

echo ""
echo "Setup complete!"
echo "To activate the environment, run: source venv/bin/activate"
echo "To run tests, execute: ./run_tests.sh"
