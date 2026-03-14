#!/bin/bash
# Stop script for Project Management MVP
cd "$(dirname "$0")/.."
cd backend
docker compose down
echo "App stopped"