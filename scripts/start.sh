#!/bin/bash
# Start script for Project Management MVP
cd "$(dirname "$0")/.."
cd backend
docker compose up --build -d
echo "App started at http://localhost:8000"