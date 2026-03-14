#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Building frontend..."
cd "$ROOT/frontend"
npm run build

echo "Copying frontend build to backend/static..."
rm -rf "$ROOT/backend/static"
cp -r "$ROOT/frontend/out" "$ROOT/backend/static"

echo "Preparing Docker build context..."
rm -rf /root/pm-build
cp -r "$ROOT/backend" /root/pm-build

echo "Building Docker image..."
docker build -t pm-app /root/pm-build

echo "Starting container..."
docker rm -f pm-app 2>/dev/null || true
docker run -d --name pm-app -p 8000:8000 -e PYTHONPATH=/app pm-app

echo "App started at http://localhost:8000"
