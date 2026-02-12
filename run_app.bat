@echo off
echo ==========================================
echo   Smart API Manager - Setup & Run Script
echo ==========================================

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.8+ and try again.
    pause
    exit /b
)

:: Create Virtual Environment if not exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate Venv
call venv\Scripts\activate

:: Install Dependencies
if not exist "venv\installed.flag" (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo. > venv\installed.flag
)

:: Start Backend
echo Starting Backend Server...
start "Smart API Backend" cmd /k "call venv\Scripts\activate && uvicorn backend.main:app --reload"

:: Wait a bit for backend to start
timeout /t 3 /nobreak >nul

:: Start Frontend
echo Starting Frontend Dashboard...
start "Smart API Dashboard" cmd /k "call venv\Scripts\activate && streamlit run frontend/dashboard.py"

echo.
echo Application started! 
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8501
echo.
echo Press any key to exit this launcher (Servers will stay running).
pause
