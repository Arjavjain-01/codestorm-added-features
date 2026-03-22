@echo off
REM ===================================================================
REM AI-Powered Peer Debate Simulator - Quick Start Script
REM Codestorm 2026 Hackathon
REM ===================================================================

echo.
echo ======================================================================
echo   AI-POWERED PEER DEBATE SIMULATOR v4.0 - CODESTORM 2026
echo ======================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python found
python --version
echo.

REM Check if dependencies are installed
echo Checking dependencies...
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
) else (
    echo [OK] Dependencies already installed
)
echo.

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from template...
    if exist .env.example (
        copy .env.example .env
        echo [OK] .env file created
        echo.
        echo NOTE: Edit .env to add your OpenAI API key (optional)
        echo.
    ) else (
        echo [WARNING] .env.example not found, creating default .env
        echo OPENAI_API_KEY=your_api_key_here > .env
    )
) else (
    echo [OK] .env file exists
)
echo.

REM Start the server
echo ======================================================================
echo   Starting Debate Simulator Server...
echo ======================================================================
echo.
echo Server will start at: http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:8000/frontend/demo-ultimate.html
echo API Docs: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py

pause
