@echo off
REM Start script for Project Management MVP
cd /d "%~dp0.."
cd backend
docker compose up --build -d
echo App started at http://localhost:8000
pause