@echo off
setlocal
set ROOT=%~dp0..

echo Building frontend...
cd /d "%ROOT%\frontend"
call npm ci --silent
call npm run build

echo Copying frontend build to backend\static...
rmdir /s /q "%ROOT%\backend\static" 2>nul
xcopy /e /i /q "%ROOT%\frontend\out" "%ROOT%\backend\static"

echo Starting Docker...
cd /d "%ROOT%\backend"
docker compose up --build -d
echo App started at http://localhost:8000
pause
