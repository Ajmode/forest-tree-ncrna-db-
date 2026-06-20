@echo off
chcp 65001 >nul
title Forest Tree ncRNA Database

echo ================================================
echo   Forest Tree ncRNA Database
echo ================================================
echo.
echo   Starting servers...
echo.

REM ── Backend ──────────────────────────────────────────────
start "ncRNA Backend" /min cmd /c "cd /d "%~dp0backend" && "%~dp0backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level warning"
echo   [1/2] Backend  -> http://localhost:8000

REM ── Frontend ─────────────────────────────────────────────
start "ncRNA Frontend" /min cmd /c "cd /d "%~dp0frontend" && npm run dev"
echo   [2/2] Frontend -> http://localhost:5173

REM ── Wait for servers ─────────────────────────────────────
echo.
echo   Waiting for servers to be ready...
:wait_backend
timeout /t 1 /nobreak >nul
curl -s http://localhost:8000/api/health >nul 2>&1
if %errorlevel% neq 0 goto wait_backend

:wait_frontend
timeout /t 1 /nobreak >nul
curl -s http://localhost:5173 >nul 2>&1
if %errorlevel% neq 0 goto wait_frontend

REM ── Open browser ─────────────────────────────────────────
echo   Opening browser...
start "" http://localhost:5173

echo.
echo   ================================================
echo     Website is now open in your browser
echo.
echo     Backend  : http://localhost:8000
echo     API Docs : http://localhost:8000/docs
echo     Frontend : http://localhost:5173
echo   ================================================
echo.
echo   Press any key to stop all servers.
pause >nul

REM ── Cleanup ──────────────────────────────────────────────
taskkill /FI "WINDOWTITLE eq ncRNA Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq ncRNA Frontend*" /T /F >nul 2>&1
echo   Servers stopped.
timeout /t 2 >nul
