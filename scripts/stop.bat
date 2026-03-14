@echo off
REM Stop script for Project Management MVP
cd /d "%~dp0.."
cd backend
docker compose down
echo App stopped
pause