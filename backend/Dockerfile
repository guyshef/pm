# Stage 1: Build frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Backend
FROM python:3.11-slim
RUN pip install uv
WORKDIR /app
COPY backend/pyproject.toml .
RUN uv pip install --system fastapi "uvicorn[standard]"
COPY backend/app/ ./app/
COPY --from=frontend-builder /frontend/out/ ./static/
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
