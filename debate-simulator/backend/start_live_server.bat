@echo off
echo.
echo ========================================
echo   Concept-Doctor AI Tutor - Live Server
echo ========================================
echo.
echo Starting server at: http://127.0.0.1:8000
echo API Docs at: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

cd /d "%~dp0"
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

pause
