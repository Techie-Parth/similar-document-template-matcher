@echo off
setlocal

cd /d "%~dp0"

echo Starting Similar Document Template Matching System...
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo Python is not available in PATH.
  echo Please install Python or open the project from a terminal where python works.
  pause
  exit /b 1
)

where npm.cmd >nul 2>nul
if errorlevel 1 (
  echo Node.js / npm is not available in PATH.
  echo Please install Node.js or open the project from a terminal where npm works.
  pause
  exit /b 1
)

if not exist "frontend\node_modules" (
  echo Installing frontend dependencies...
  pushd frontend
  call npm.cmd install
  if errorlevel 1 (
    echo Frontend dependency installation failed.
    pause
    exit /b 1
  )
  popd
)

echo Starting backend on http://127.0.0.1:8000
start "Document Matcher Backend" cmd /k "cd /d ""%~dp0backend"" && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

echo Starting frontend on http://127.0.0.1:5173
start "Document Matcher Frontend" cmd /k "cd /d ""%~dp0frontend"" && npm.cmd run dev -- --host 127.0.0.1 --port 5173"

echo Waiting for servers...
timeout /t 6 /nobreak >nul

start "" "http://127.0.0.1:5173"

echo.
echo App opened in your browser.
echo Keep the two terminal windows open while using the project.
echo Close those windows to stop the app.
echo.
pause
