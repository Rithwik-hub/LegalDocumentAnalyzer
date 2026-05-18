@echo off
echo ========================================
echo  Legal Document Risk Analyzer
echo ========================================
echo.
echo Starting backend on http://localhost:8000
echo Starting frontend on http://localhost:5173
echo.
echo Press Ctrl+C in each window to stop.
echo ========================================

:: Start backend
start "Backend" cmd /k "cd legal-risk-analyzer\backend && python -m uvicorn app.main:app --reload --port 8000"

:: Wait a moment for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend
start "Frontend" cmd /k "cd legal-risk-analyzer\frontend && npm run dev"

:: Open browser after a few seconds
timeout /t 5 /nobreak >nul
start http://localhost:5173
