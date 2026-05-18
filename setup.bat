@echo off
echo ========================================
echo  Legal Document Risk Analyzer - Setup
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

:: Check Node
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Install Node.js 18+ from https://nodejs.org
    pause
    exit /b 1
)

echo [1/3] Installing backend dependencies...
cd legal-risk-analyzer\backend
pip install -r requirements.txt --quiet
cd ..\..

echo [2/3] Installing frontend dependencies...
cd legal-risk-analyzer\frontend
call npm install --silent
cd ..\..

echo.
echo ========================================
echo  Setup complete! Run start.bat to launch
echo ========================================
pause
