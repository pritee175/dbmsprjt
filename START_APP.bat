@echo off
echo ========================================
echo   LOAN MANAGEMENT SYSTEM
echo ========================================
echo.
echo Starting Flask application...
echo.
echo The app will be available at:
echo http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

cd /d "%~dp0"
python app.py

pause
