@echo off
echo Setting up Smart Document Summarizer...
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.8 or higher.
    exit /b 1
)

REM Check Node.js
echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed. Please install Node.js 14 or higher.
    exit /b 1
)

REM Setup backend
echo.
echo Setting up Python backend...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Backend setup complete!
deactivate
cd ..

REM Setup frontend
echo.
echo Setting up React frontend...
cd frontend

echo Installing Node.js dependencies...
call npm install

echo Frontend setup complete!
cd ..

echo.
echo Setup complete!
echo.
echo To run the application:
echo   1. Start backend: cd backend ^&^& venv\Scripts\activate ^&^& python app.py
echo   2. Start frontend: cd frontend ^&^& npm start
echo.

pause

