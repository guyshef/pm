FROM python:3.11-slim
RUN pip install uv
WORKDIR /app
COPY pyproject.toml .
RUN uv pip install --system fastapi "uvicorn[standard]" anthropic
COPY app/ ./app/
COPY static/ ./static/
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
