#!/bin/bash

echo "Setting up Smart Document Summarizer..."
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Node.js version
echo "Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed. Please install Node.js 14 or higher."
    exit 1
fi

# Setup backend
echo ""
echo "Setting up Python backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Backend setup complete!"
deactivate
cd ..

# Setup frontend
echo ""
echo "Setting up React frontend..."
cd frontend

echo "Installing Node.js dependencies..."
npm install

echo "Frontend setup complete!"
cd ..

echo ""
echo "Setup complete!"
echo ""
echo "To run the application:"
echo "  1. Start backend: cd backend && source venv/bin/activate && python app.py"
echo "  2. Start frontend: cd frontend && npm start"
echo ""
echo "Or use the start.sh script to run both servers."

